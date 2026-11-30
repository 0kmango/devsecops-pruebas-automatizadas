# Guía 3.2.2 – Pruebas automatizadas (DevSecOps)

Este repositorio conserva el proyecto base de la guía 3.2.3 y añade la
aplicación **intencionalmente vulnerable** y el pipeline de la guía 3.2.2.

## Archivos añadidos / modificados

| Archivo | Descripción |
|---|---|
| `app.py` | Aplicación Flask vulnerable: XSS reflejado (`/hello`, `/search`), SSTI, SQLi (`/login`), Command Injection (`/ping`), `debug=True` y secreto hardcodeado. |
| `requirements.txt` | Dependencias antiguas con CVEs conocidos (Flask 1.0, Jinja2 2.10, requests 2.19.1, PyYAML 3.13). |
| `Dockerfile` | Imagen `python:3.8-slim` que expone la app en el puerto 5000. |
| `tests/test_app.py` | Pruebas unitarias con pytest (etapa *Test*). |
| `Jenkinsfile` | Pipeline: Build → Test → Analyze → Security Test → Deploy. |
| `sonar-project.properties` | Configuración del análisis estático en SonarQube. |

## Pipeline en Jenkins

1. **Build** – `docker build` de la imagen de la app.
2. **Test** – `pytest -v` dentro del contenedor.
3. **Analyze** – `sonar-scanner` contra SonarQube (`http://172.17.0.1:9000`).
4. **Security Test** – OWASP Dependency-Check + OWASP ZAP baseline.
5. **Deploy** – contenedor de la app publicado en `http://localhost:5000`.

## Evidencia de vulnerabilidad

```bash
curl "http://localhost:5000/hello?name=TEST"
curl "http://localhost:5000/hello?name=<script>alert(1)</script>"
```

> ⚠️ Código vulnerable a propósito, solo para laboratorio académico.
