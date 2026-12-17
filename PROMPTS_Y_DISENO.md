# Prompts y Diseño — Control de Clases, Asistencia y Pagos

## 1. Diseño de Integración de Cobros y Comprobantes (PDF / Imagen)
- **Cobros con Mercado Pago:** Preferencias/links de pago con `external_reference` apuntando al cobro/cargo interno y `notification_url` (webhook) idempotente que consulta el estado real del `payment_id` en la API de Mercado Pago.
- **Modalidades de cobro:** `mensual`, `semanal` y `por_clase`, más `actividades_extra` con un subconjunto de alumnos convocados (ej. 12 de 20) y registro separado de egresos (ej. pago a jueces/árbitros).
- **Carga y lectura de comprobantes:** Aceptar `PDF`, `JPG`, `PNG` o `WEBP`, almacenar en storage con hash `sha256` para detectar duplicados, extraer campos clave (`monto`, `fecha_operacion`, `moneda`, `emisor`, `receptor`, `numero_operacion`, `origen`) mediante extracción de texto nativo en PDF o modelo multimodal/OCR en imágenes, y confirmar con revisión del profesor.

## 2. Prompt para el MVP Local (Single-User)
Aplicación local para un profesor sin login ni integraciones externas obligatorias, con persistencia local (SQLite + carpeta `/uploads` para comprobantes).
