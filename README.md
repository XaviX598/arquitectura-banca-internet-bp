# Arquitectura de Banca por Internet — BP

Solución al reto de **Arquitectura de Soluciones**: diseño de un sistema de banca por internet (consulta de movimientos, transferencias y pagos propios e interbancarios, onboarding con reconocimiento facial) modelado con **C4** e infraestructura en **AWS**.

📄 **Entregable principal:** [`docs/Arquitectura-Banca-Internet-BP.pdf`](docs/Arquitectura-Banca-Internet-BP.pdf)

## Contenido del documento

| # | Sección |
|---|---------|
| 4–6 | **C4**: Contexto, Contenedores y Componentes (vista global + transferencias, clientes frecuentes, auditoría, onboarding/autenticación y front-end) |
| 7 | Autenticación OAuth 2.0 / OIDC: Authorization Code + PKCE, BFF Token Handler, DPoP, PAR (FAPI 2.0), biometría y step-up |
| 8 | Onboarding con reconocimiento facial (liveness ISO 30107-3, KYC, vínculo de dispositivo) |
| 9 | Front-end (Angular vs React) y móvil (Flutter vs React Native) |
| 10–13 | Integración, patrones (Saga, Outbox, CQRS, ACL, Circuit Breaker…), datos, clientes frecuentes, auditoría inmutable, notificaciones |
| 14–17 | AWS multi-AZ + DR Warm Standby, seguridad (STRIDE), observabilidad con SLOs, auto-healing y DevSecOps |
| 18 | Estrategia de pruebas con ejemplos (ArchUnit, Pact, k6) |
| 19–20 | Marco normativo (Ecuador e internacional) y costos (FinOps) |
| 21 | 20 ADRs con alternativas evaluadas y justificación teórica |

## Estructura del repositorio

```
docs/
  Arquitectura-Banca-Internet-BP.pdf   # entregable
  src/documento.html, estilos.css      # fuente del documento
diagrams/
  src/*.mmd, *.svg                     # diagramas como código (Mermaid / SVG)
  png/*.png, *.svg                     # diagramas renderizados en alta resolución
build/
  build.py                             # renderiza diagramas y genera el PDF
  infra_svg.py                         # genera el diagrama de infraestructura AWS
tools/mermaid.min.js                   # Mermaid 11 (licencia MIT) para build offline
```

## Regenerar diagramas y PDF

Requisitos: Python 3.12+, Google Chrome instalado.

```powershell
pip install playwright
python build/infra_svg.py
python build/build.py
```

`build.py diagrams` o `build.py pdf` ejecutan sólo una de las etapas.
