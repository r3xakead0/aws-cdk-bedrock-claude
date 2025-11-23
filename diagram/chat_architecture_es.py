from diagrams import Diagram, Cluster, Edge
from diagrams.aws.compute import Lambda
from diagrams.aws.ml import Bedrock
from diagrams.aws.network import APIGateway
from diagrams.aws.storage import S3
from diagrams.onprem.client import Users, Client

with Diagram("Arquitectura Chat con Amazon Bedrock", show=False, direction="LR", graph_attr={"fontsize": "20", "fontname": "Times-Roman", "pad": "0.2"}, filename="chat_architecture_es", outformat="png",):
    usuario = Users("Usuario")

    # 🎨 Colores personalizados por grupo
    frontend_color = "lightblue"
    api_color = "gold"
    logic_color = "lightgreen"
    ai_color = "violet"

    with Cluster("Frontend", graph_attr={"bgcolor": frontend_color, "style": "filled"}):
        frontend = Client("Frontend (Web)")
        s3 = S3("Contenido estático\n(S3 Website Hosting)")

    with Cluster("Capa API", graph_attr={"bgcolor": api_color, "style": "filled"}):
        api_gateway = APIGateway("Amazon API Gateway")

    with Cluster("Lógica Backend", graph_attr={"bgcolor": logic_color, "style": "filled"}):
        lambda_fn = Lambda("AWS Lambda")

    with Cluster("Inteligencia Artificial", graph_attr={"bgcolor": ai_color, "style": "filled"}):
        bedrock = Bedrock("Amazon Bedrock (Claude)")

    # Flujo principal (POST /chat)
    usuario >> Edge(label="POST /chat") >> frontend >> api_gateway >> lambda_fn >> bedrock

    # Flujo de contenido estático
    usuario >> Edge(label="Contenido estático") >> s3
