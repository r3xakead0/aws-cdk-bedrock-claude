# Bedrock Claude Demo (AWS CDK / Python)

Proyecto de referencia que expone un chat con Amazon Bedrock (Claude 3.5 sonnet) mediante AWS Lambda, Amazon API Gateway y un sitio estático en Amazon S3. Incluye una pequeña SPA para interactuar con el modelo desde el navegador.

## Arquitectura

![chat diagram architecture](chat_architecture_es.png)

Componentes clave del repo:
- `app.py`: inicializa la aplicación CDK y crea la `BedrockClaudeStack`.
- `stacks/bedrock_claude_stack.py`: define Lambda, API Gateway y el bucket S3.
- `lambda/chat/index.py`: handler que invoca el modelo de Bedrock.
- `frontend/`: contiene `index.html` y `app.js` para la interfaz.

## Requisitos previos

- AWS CLI configurada (`aws configure`) con credenciales que puedan desplegar CDK.
- Acceso habilitado en la cuenta/región al modelo Claude que quieres usar.
- Python 3.10+ y Node.js.
- [UV](https://github.com/astral-sh/uv) instalado (`curl -LsSf https://astral.sh/uv/install.sh | sh`).
- AWS CDK v2 (`npm install -g aws-cdk` o usar `npx aws-cdk`).

> Región recomendada: `us-east-1`, donde Claude 3.5 Sonnet suele estar disponible.

## Configuración local

```bash
# Crear entorno virtual con uv
uv venv

# Activar un entorno virtual
source .venv/bin/activate

# Instalar dependencias del proyecto con uv
uv sync

# Desactivar un entorno virtual
deactivate
```

## Despliegue con CDK

1. **Bootstrap** (una sola vez por cuenta y región):
   ```bash
   cdk bootstrap aws://$CDK_DEFAULT_ACCOUNT/$CDK_DEFAULT_REGION
   ```

2. **Sintetizar** para validar la plantilla:
   ```bash
   cdk synth
   ```

3. **Desplegar**:
   ```bash
   cdk deploy \
     -c modelId=anthropic.claude-3-5-sonnet-20240620-v1:0  # opcional, ver Configuración
   ```

Al finalizar obtendrás dos salidas:
- `ApiUrl`: endpoint HTTPS (incluye `/chat`).
- `WebsiteUrl`: dirección pública del sitio estático en S3.

## Uso del frontend

1. Abre `WebsiteUrl` en el navegador (o `frontend/index.html` en local para pruebas).
2. Pega la URL de `ApiUrl` en el campo “API URL” y pulsa “Guardar”.
3. Agrega un "System prompt" (Opcional). 
4. Escribe tu mensaje y pulsa “Enviar”.

    ![chat demo](chat_web.png)

5. La respuesta se mostrará en el panel inferior.

Ejemplo:

    ```bash
    Yes, I'm familiar with buckets in various contexts. The term "bucket" can have different meanings depending on the context:

    1. In everyday usage, a bucket is a container used for carrying or storing liquids or other materials.

    2. In computer science and cloud computing:
      - A bucket is a fundamental container for storing data in object storage services like Amazon S3 (Simple Storage Service).
      - It's used to organize and control access to data objects.
    
    3. In data structures, a bucket is a container that can hold multiple items, often used in hash tables or for sorting algorithms (e.g., bucket sort).
    
    4. In statistics and data analysis, data can be grouped into "buckets" or ranges for easier analysis or visualization.
    
    5. In project management, "bucket" might refer to a category or group of related tasks or resources.
    
    Given that you're asking about buckets in the context of an AWS expert, I assume you're most likely referring to S3 buckets or similar cloud storage concepts. If you have a more specific question about buckets in a particular context, please feel free to ask.
    ```

> La URL se guarda en `localStorage` bajo la clave `claude_api`.

## Configuración del modelo

- Valor por defecto: `anthropic.claude-3-5-sonnet-20240620-v1:0`.
- Puedes cambiarlo durante el deploy:

  ```bash
  cdk deploy -c modelId=<model-id-con-sufijo-v1:0>
  ```

- El valor se utiliza para:
  - La variable de entorno `MODEL_ID` en la Lambda (`lambda/chat/index.py`).
  - La política IAM que permite `bedrock:InvokeModel`.

Si el modelo no coincide o no tienes acceso aprobado, verás errores `AccessDeniedException` o `ValidationException`.

## Variables de la Lambda

En `stacks/bedrock_claude_stack.py` puedes ajustar:
- `MAX_TOKENS` (por defecto `512`).
- `TEMPERATURE` (por defecto `0.2`).

Tras modificarlos, vuelve a ejecutar `cdk deploy`.

## Pruebas rápidas

Las pruebas unitarias del handler se encuentran en `tests/test_handler.py`.

```bash
# Verificar que el código Python compila
uv run python -m compileall app.py stacks lambda

# Ejecutar pruebas unitarias del handler Lambda
uv run python -m unittest discover -s tests

# Probar el endpoint directamente
curl -X POST "$API_URL" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hola Claude, ¿puedes resumir AWS CDK?"}'
```

## Solución de problemas

- **AccessDeniedException al invocar el modelo**
  - Verifica que desplegaste con `-c modelId` correcto.
  - Asegúrate de que el modelo está habilitado en la región elegida.

- **ValidationException: model identifier invalid**
  - Incluye el sufijo `-v1:0` en el identificador.
  - Confirma que el modelo existe en la región de despliegue.

- **CORS al llamar desde el navegador**
  - El API permite `POST` y `OPTIONS` desde cualquier origen. Si cambias el método, ajusta `allow_methods`.

## Limpieza

Para evitar cargos, destruye los recursos cuando termines:

```bash
cdk destroy
```

El bucket S3 se elimina automáticamente gracias a `auto_delete_objects=True` y `RemovalPolicy.DESTROY`.

## Roadmap sugerido

- Proteger el API con IAM, API Keys o Amazon Cognito.
- Agregar soporte de streaming (la política ya lo permite).
- Publicar el frontend detrás de CloudFront y TLS propio.
