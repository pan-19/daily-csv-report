# daily-csv-report

Genera un reporte HTML desde un CSV (local o URL) y lo envía por email (SMTP).

## Requisitos
- Python 3.8+
- pandas (`pip install pandas`)

## Uso (preview)
```bash
python3 report.py --csv sample_data.csv --to tu@correo.com --dry-run
```

## Enviar por email
```bash
python3 report.py --csv sample_data.csv --smtp-user tu@gmail.com --smtp-pass APP_PASSWORD --to destinatario@dominio.com
```
