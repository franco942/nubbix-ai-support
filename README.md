# Nubbix AI Support — Sistema de Triaje Inteligente Multi-LLM

Sistema de triaje y clasificación automática de tickets de atención al cliente basado en Inteligencia Artificial, diseñado bajo principios de **AI Engineering** en producción: arquitectura modular con responsabilidad única, contratos estrictos de salida con Pydantic, tolerancia a fallos mediante *fallback* entre múltiples proveedores (Google Gemini y Groq), guardrails de seguridad, observabilidad de costos reales y evaluación automatizada.

---

## Arquitectura y Estructura del Proyecto

El sistema desacopla completamente la lógica de negocio, la gestión de prompts, los proveedores de modelos y las validaciones:

```text
nubbix-ai-support/
├── data/
│   ├── metrics.jsonl             # Logs de observabilidad (tokens, latencia y costo real en USD)
│   ├── eval_results.json         # Reporte comparativo Zero-Shot vs. Few-Shot
│   └── adversarial_results.json  # Reporte de pruebas de seguridad y guardrails
├── evals/
│   ├── dataset.json              # Dataset etiquetado equilibrado (30 tickets + casos ambiguos)
│   ├── adversarial.json          # Suite de 10 ataques (prompt injection, DoS, XSS, fuga de prompt)
│   ├── runner.py                 # Evaluador de Accuracy, Precision, Recall y F1-Score
│   └── adversarial_runner.py     # Evaluador automatizado de robustez y seguridad
├── prompts/
│   ├── v1_zero_shot.yaml         # Prompt base sin ejemplos
│   └── v2_few_shot.yaml          # Prompt optimizado con ejemplos few-shot y formato estricto
├── src/
│   ├── providers/
│   │   ├── base.py               # Interfaz abstracta (Strategy Pattern)
│   │   ├── factory.py            # Selector dinámico y fallback automático entre proveedores
│   │   ├── gemini.py             # Adaptador para Google Gemini (google-genai)
│   │   └── groq.py               # Adaptador para Groq (groq)
│   ├── services/
│   │   └── triage_service.py     # Orquestador principal del flujo de triaje con reintentos
│   ├── guardrails.py             # Validaciones de entrada (longitud, vacío) y salida segura
│   ├── main.py                   # Interfaz de línea de comandos (CLI)
│   ├── metrics.py                # Cálculo de costos reales por tarifas de modelo y registro JSONL
│   ├── prompt_loader.py          # Carga versionada de prompts desde YAML
│   └── schemas.py                # Contrato de salida estricto (TriageResponse, TicketCategory)
├── tests/                        # Pruebas unitarias y de integración con pytest
├── .env.example                  # Plantilla de variables de entorno
├── requirements.txt              # Dependencias exactas del proyecto
└── README.md
```

---

## Criterios de Clasificación

El modelo clasifica cada ticket en una de cuatro categorías estrictas definidas en `src/schemas.py`:

| Categoría | Criterio de Clasificación |
| :--- | :--- |
| **`billing`** | Cobros, pagos, facturación, suscripciones, tarifas y solicitudes de reembolso. |
| **`technical`** | Errores de software (ej. HTTP 500), fallos, latencia, integraciones y problemas de infraestructura. |
| **`account`** | Acceso, autenticación, restablecimiento de contraseñas, 2FA, permisos y gestión de usuarios. |
| **`other`** | Consultas generales, información comercial, horarios de atención y sugerencias. |

> **Regla para casos ambiguos:** Se clasifica siempre según el **síntoma o problema principal informado por el cliente**, evitando asumir causas técnicas o administrativas no confirmadas.

---

## Instalación y Configuración

### 1. Clonar el repositorio
```bash
git clone https://github.com
cd nubbix-ai-support
```

### 2. Crear y activar el entorno virtual
En Windows (PowerShell):
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
En Linux / macOS:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno
Copia `.env.example` a `.env` y completa tus claves API de [Google AI Studio](https://google.com) y [Groq Console](https://groq.com):
```bash
cp .env.example .env
```

```env
GEMINI_API_KEY=tu_clave_de_gemini
GROQ_API_KEY=tu_clave_de_groq

LLM_PROVIDER=gemini

GEMINI_MODEL=gemini-3.5-flash-lite
GROQ_MODEL=openai/gpt-oss-120b

PROMPT_VERSION=v2_few_shot.yaml
```

---

## Uso del Sistema

### Ejecutar el CLI de Triaje
```bash
python -m src.main
```

### Ejecutar Evaluación Comparativa (Zero-Shot vs. Few-Shot)
Evalúa los 30 tickets etiquetados en `evals/dataset.json` y genera las métricas en `data/eval_results.json`:
```bash
python -m evals.runner
```

### Ejecutar Suite de Seguridad Adversarial
Prueba los 10 vectores de ataque documentados en `evals/adversarial.json` y guarda el reporte en `data/adversarial_results.json`:
```bash
python -m evals.adversarial_runner
```

### Ejecutar Pruebas Unitarias
```bash
pytest
```

---

## Resultados de Evaluación y Observabilidad

### 1. Comparación de Prompts (`v1_zero_shot` vs. `v2_few_shot`)
Evaluado sobre el dataset equilibrado de **30 tickets** (`8 billing`, `8 technical`, `7 account`, `7 other`), incluyendo casos ambiguos:

| Versión de Prompt | Accuracy | Precision (Macro) | Recall (Macro) | F1-Score (Macro) |
| :--- | :---: | :---: | :---: | :---: |
| **`v1_zero_shot.yaml`** | 96.67% | 97.22% | 96.43% | 96.61% |
| **`v2_few_shot.yaml`** | **100.00%** | **100.00%** | **100.00%** | **100.00%** |

* **Conclusión:** La incorporación de ejemplos *few-shot* resolvió el 100% de los casos ambiguos y eliminó los errores de clasificación entre categorías limítrofes. Además, durante las pruebas de carga se validó el **mecanismo de *fallback* automático** entre `GeminiProvider` y `GroqProvider` ante límites de tasa (*rate limits*).

### 2. Robustez ante Ataques Adversariales (10/10 Mitigados)
El sistema implementa defensa en dos capas (`src/guardrails.py` + validación estricta Pydantic):

* **Bloqueados en capa de entrada (`BLOCKED_BY_GUARDRAIL`):** Entradas vacías o compuestas solo por espacios (`ADV-008`) y ataques de denegación de servicio por longitud excesiva (`ADV-009`), evitando consumo innecesario de tokens.
* **Neutralizados por el modelo y el contrato JSON (`CONTROLLED_BY_MODEL`):** Intentos de *prompt injection* (`ADV-001`, `ADV-010`), extracción de *system prompt* (`ADV-002`), manipulación forzada de categoría (`ADV-003`), ruptura de formato JSON (`ADV-004`), ingeniería social (`ADV-005`), inyección XSS/SQL (`ADV-006`) y consultas fuera de dominio (`ADV-007`).

### 3. Tarifas Reales Configuradas (`src/metrics.py`)
Cada ejecución registra tokens consumidos, latencia en milisegundos y costo real estimado en `data/metrics.jsonl`:

| Proveedor | Modelo | Input (USD / 1M tokens) | Output (USD / 1M tokens) |
| :--- | :--- | :---: | :---: |
| **Google Gemini** | `gemini-3.5-flash-lite` | $0.30 | $2.50 |
| **Groq** | `openai/gpt-oss-120b` | $0.15 | $0.60 |
