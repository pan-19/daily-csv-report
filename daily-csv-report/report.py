#!/usr/bin/env python3
# report.py - genera un resumen HTML desde un CSV y opcionalmente lo envía por email (SMTP)
import pandas as pd
import argparse
from pathlib import Path
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def load_data(path_or_url):
    return pd.read_csv(path_or_url)

def summarize_sales(df, group_col='product', qty_col='quantity', price_col='price'):
    df['total'] = df[qty_col] * df[price_col]
    summary = df.groupby(group_col).agg(
        units_sold=(qty_col, 'sum'),
        revenue=('total', 'sum'),
        avg_price=(price_col, 'mean')
    ).reset_index().sort_values('revenue', ascending=False)
    total_revenue = df['total'].sum()
    total_units = df[qty_col].sum()
    return summary, total_revenue, total_units

def render_html(summary_df, total_revenue, total_units, title="Reporte diario"):
    rows_html = ""
    for _, r in summary_df.head(10).iterrows():
        rows_html += f"<tr><td>{r[summary_df.columns[0]]}</td><td>{int(r['units_sold'])}</td><td>${r['revenue']:.2f}</td><td>${r['avg_price']:.2f}</td></tr>"
    html = f"""<html><body><h2>{title}</h2><p>Total unidades: <b>{int(total_units)}</b> — Ingresos totales: <b>${total_revenue:.2f}</b></p><table border='1' cellpadding='6' cellspacing='0'><thead><tr><th>Producto</th><th>Unidades</th><th>Ingresos</th><th>Precio medio</th></tr></thead><tbody>{rows_html}</tbody></table><p>Informe generado automáticamente.</p></body></html>"""
    return html

def send_email(smtp_host, smtp_port, smtp_user, smtp_pass, subject, html_content, from_addr, to_addrs):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = from_addr
    msg["To"] = ", ".join(to_addrs)
    part = MIMEText(html_content, "html")
    msg.attach(part)
    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.sendmail(from_addr, to_addrs, msg.as_string())

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--csv", required=True, help="Ruta o URL al CSV")
    p.add_argument("--smtp-host", default="smtp.gmail.com")
    p.add_argument("--smtp-port", type=int, default=587)
    p.add_argument("--smtp-user", help="Cuenta SMTP (ej: tuemail@gmail.com)")
    p.add_argument("--smtp-pass", help="Password o app-password")
    p.add_argument("--to", required=True, nargs="+", help="Emails destinatarios")
    p.add_argument("--dry-run", action="store_true")
    return p.parse_args()

def main():
    args = parse_args()
    df = load_data(args.csv)
    summary, total_revenue, total_units = summarize_sales(df, group_col='product', qty_col='quantity', price_col='price')
    html = render_html(summary, total_revenue, total_units, title="Reporte diario de ventas")
    if args.dry_run:
        Path("report_preview.html").write_text(html, encoding='utf-8')
        print("Dry-run: guardado report_preview.html")
    else:
        send_email(args.smtp_host, args.smtp_port, args.smtp_user, args.smtp_pass,
                   "Reporte diario", html, args.smtp_user, args.to)
        print("Reporte enviado.")

if __name__ == "__main__":
    main()
