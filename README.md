# Bedrock Claude Demo (AWS CDK / Python)


Demo de chat contra Bedrock Claude usando Lambda + API Gateway + S3 static website.


## Despliegue rápido


> Recomendado: región `us-east-1` con acceso al modelo habilitado.


```bash
# 1) Crear y activar un venv
python3 -m venv .venv && source .venv/bin/activate


# 2) Instalar dependencias
pip install -r requirements.txt


# 3) Bootstrap (solo primera vez por cuenta/region)
cdk bootstrap aws://$CDK_DEFAULT_ACCOUNT/$CDK_DEFAULT_REGION


# 4) Synth y Deploy
cdk synth
cdk deploy