# Cloud Run + Cloud Run Functions (Cloud Functions v2)

Proyecto de ejemplo para: **desplegar un servicio HTTP en Cloud Run** y **una función HTTP en Cloud Run Functions (Cloud Functions 2nd gen)**, con enfoque en buenas prácticas (12-Factor, seguridad, observabilidad y costos).

---

## 1) Qué incluye

* **Lab 1 (Cloud Run):** servicio HTTP (contenedor) desplegado desde código fuente.
* **Lab 2 (Cloud Run Functions / Functions v2):** función HTTP desplegada desde código fuente.
* Comandos listos para **Windows 11 (PowerShell)**.

---

## 2) Prerrequisitos

### Cuenta / Proyecto

* Un proyecto en GCP con **Billing activo**.
* Permisos típicos (o rol equivalente) para:

  * Habilitar APIs
  * Desplegar Cloud Run
  * Desplegar Cloud Functions (gen2)
  * Ver logs

### Herramientas en Windows 11

* **Google Cloud CLI (`gcloud`)** instalado. -> https://docs.cloud.google.com/sdk/docs/install-sdk?hl=es
* PowerShell (Windows 11).

Opcional (No recomendado):

* Usar **Cloud Shell** si no quieres instalar local.

---

## 3) Estructura del proyecto

```text
.
├─ cloudrun-hello/
│  ├─ main.py
│  ├─ requirements.txt
│  └─ Procfile
└─ fn-hello/
   ├─ main.py
   └─ requirements.txt
```

* `cloudrun-hello/`: servicio HTTP para Cloud Run.
* `fn-hello/`: función HTTP para Cloud Run Functions (gen2).

---

## 4) Variables de entorno (PowerShell)

En PowerShell, define estas variables (ajusta valores):

```powershell
$PROJECT_ID="TU_PROJECT_ID" -> Lo pueden revisar desde GCP en la vista de proyectos
$REGION="us-central1"
```

Selecciona el proyecto:

```powershell
gcloud config set project $PROJECT_ID
```

---

## 5) Habilitar APIs (1 sola vez por proyecto)

```powershell
gcloud services enable `
  artifactregistry.googleapis.com `
  cloudbuild.googleapis.com `
  run.googleapis.com `
  logging.googleapis.com `
  cloudfunctions.googleapis.com
```

---

## 6) Lab 1 — Desplegar Cloud Run (desde source)

### 6.1 Deploy

Desde la carpeta del servicio:

```powershell
cd cloudrun-hello

gcloud run deploy cloudrun-hello `
  --source . `
  --region $REGION `
  --allow-unauthenticated
```

> Para desarrollo inicial, se permite público \(--allow-unauthenticated\). En producción: usar IAM y autenticación.

### 6.2 Obtener URL y probar

```powershell
$RUN_URL = (gcloud run services describe cloudrun-hello --region $REGION --format="value(status.url)")

curl.exe $RUN_URL
curl.exe "$RUN_URL/healthz"
curl.exe -X POST "$RUN_URL/echo" -H "Content-Type: application/json" -d '{ "name": "Carla" }'
```

### 6.3 Ver logs

```powershell
gcloud beta run services logs read cloudrun-hello --region $REGION --limit 50
```

O directo en la consola de google en la pestaña de observabilidad

### 6.4 Ajustes rápidos (costo/performance)

* Concurrency (I/O vs CPU bound)
* Memoria
* Límite de instancias

Ejemplos:

```powershell
gcloud run services update cloudrun-hello --region $REGION --concurrency 1

gcloud run services update cloudrun-hello --region $REGION --memory 512Mi

gcloud run services update cloudrun-hello --region $REGION --max-instances 3
```

---

## 7) Lab 2 — Desplegar Cloud Run Functions (Cloud Functions gen2, HTTP)

### 7.1 Activar gen2 (recomendado)

```powershell
gcloud config set functions/gen2 true
```

### 7.2 Deploy

Desde la carpeta de la función:

```powershell
cd ..\fn-hello

gcloud functions deploy fn-hello `
  --gen2 `
  --region $REGION `
  --runtime python312 `
  --source . `
  --entry-point hello_http `
  --trigger-http `
  --allow-unauthenticated
```

### 7.3 Obtener URL y probar

```powershell
$FN_URL = (gcloud functions describe fn-hello --gen2 --region $REGION --format="value(serviceConfig.uri)")

curl.exe "$FN_URL?name=Carla"
```

### 7.4 Logs

Como es gen2, los logs también se leen como servicio en Cloud Run:

```powershell
gcloud beta run services logs read fn-hello --region $REGION --limit 50
```

---

## 8) Seguridad (mínimo viable para desarrollo)

### 8.1 Público vs autenticado

* **Público** (para demo): `--allow-unauthenticated`.
* **Autenticado** (recomendado): no uses ese flag y otorga `roles/run.invoker` solo a identidades necesarias.

Ejemplo (hacer público después) para un servicio Cloud Run:

```powershell
gcloud run services add-iam-policy-binding cloudrun-hello `
  --region $REGION `
  --member="allUsers" `
  --role="roles/run.invoker"
```

### 8.2 Secretos

Regla de oro:

* **No hardcode**, **no `.env` en repo**.
* Usa **Secret Manager** y monta como env var/volumen.

---

## 9) Observabilidad (lo mínimo)

* Logs a `stdout/stderr` (ya queda en Cloud Logging).
* Buscar:

  * Errores (5xx)
  * Latencia
  * Revisión/versión desplegada

---

## 10) Costos (palancas principales)

* Evita `min-instances` si no necesitas “cero cold start”.
* Usa `max-instances` para proteger presupuesto y servicios downstream.
* Ajusta `concurrency` según carga.

---

## 11) Limpieza (para no dejar recursos corriendo)

```powershell
gcloud run services delete cloudrun-hello --region $REGION

gcloud functions delete fn-hello --gen2 --region $REGION
```

---

## 12) Troubleshooting rápido

### 12.1 “Permission denied” / “not authorized”

* Confirma que estás en el proyecto correcto:

  ```powershell
  gcloud config get-value project
  ```
* Revisa roles del usuario o del service account.

### 12.2 Build falla al desplegar `--source .`

* Revisa que Cloud Build esté habilitado.
* Intenta:

  ```powershell
  gcloud components update
  ```

### 12.3 Curl en Windows

* En PowerShell usa `curl.exe` (no el alias de `Invoke-WebRequest`).

---
