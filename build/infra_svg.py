"""Genera diagrams/src/09-infraestructura-aws.svg con layout explícito.
ponytail: Mermaid superpone regiones con subgrafos anidados; aquí las coordenadas son fijas."""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "diagrams" / "src" / "09-infraestructura-aws.svg"
W, H = 1900, 1270
S = {  # estilos: (relleno, borde, texto)
    "aws": ("#fff4e5", "#ff9900", "#232f3e"),
    "cmp": ("#85bbf0", "#5d82a8", "#0b1f33"),
    "dr": ("#eef3f8", "#5b7a99", "#232f3e"),
    "ex": ("#5b7a99", "#3f5770", "#ffffff"),
    "per": ("#08427b", "#052e56", "#ffffff"),
    "sec": ("#fdecea", "#c0392b", "#7b241c"),
}
out = []


def box(x, y, w, h, lines, st="aws", dash=False, rx=6):
    f, b, t = S[st]
    d = ' stroke-dasharray="5 3"' if dash else ""
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" stroke="{b}" stroke-width="2"{d}/>')
    n = len(lines)
    y0 = y + h / 2 - (n - 1) * 8.5
    for i, ln in enumerate(lines):
        bold = i == 0
        size = 14 if bold else 12
        style = "font-weight:700" if bold else "font-style:italic"
        out.append(f'<text x="{x + w / 2}" y="{y0 + i * 17 + 5}" text-anchor="middle" font-size="{size}" fill="{t}" style="{style}">{escape(ln)}</text>')


def zone(x, y, w, h, label, stroke, fill="none", dash="8 4", width=2):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-dasharray="{dash}"/>')
    out.append(f'<text x="{x + 12}" y="{y + 20}" font-size="13" font-weight="700" fill="{stroke}">{escape(label)}</text>')


def arrow(pts, label=None, dash=False, lx=None, ly=None, color="#555b66", width=1.6):
    d = ' stroke-dasharray="6 4"' if dash else ""
    p = " ".join(f"{a},{b}" for a, b in pts)
    out.append(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{width}"{d} marker-end="url(#ah)"/>')
    if label:
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        lx = lx if lx is not None else (x1 + x2) / 2
        ly = ly if ly is not None else (y1 + y2) / 2 - 6
        out.append(f'<text x="{lx}" y="{ly}" text-anchor="middle" font-size="12" fill="#333" paint-order="stroke" stroke="#fff" stroke-width="4">{escape(label)}</text>')


# --- Borde global ---
box(20, 20, 190, 62, ["Clientes", "Web · App móvil"], "per", rx=30)
box(270, 20, 360, 62, ["Route 53 + Application Recovery Controller", "DNS, health checks, switch de failover regional"])
box(690, 20, 430, 62, ["CloudFront + AWS WAF + Shield Advanced", "TLS 1.3 · anti-DDoS · bot control · S3 origen de la SPA"])
arrow([(210, 51), (270, 51)])
arrow([(630, 51), (690, 51)])

# --- Región primaria ---
zone(20, 120, 1100, 800, "Región primaria us-east-1 — ACTIVA (100% del tráfico)", "#1168bd", "#fbfdff", "none")
box(400, 150, 340, 54, ["Amazon API Gateway (regional)", "authorizer JWT/DPoP · VPC Link"])
arrow([(905, 82), (905, 110), (570, 110), (570, 150)], "activo", lx=740, ly=104)
zone(40, 225, 1060, 500, "VPC 10.10.0.0/16 · sin IGW en subredes privadas · VPC Endpoints (PrivateLink)", "#2e8b57", "#f3f8fe")
for i, az in enumerate(["a", "b", "c"]):
    x = 60 + i * 350
    zone(x, 255, 330, 455, f"Zona de disponibilidad {az}", "#888", "#ffffff", "4 3", 1.2)
    out.append(f'<text x="{x + 10}" y="{297}" font-size="11" fill="#2e8b57">Subred pública</text>')
    box(x + 10, 303, 310, 44, ["NAT Gateway · ENI del NLB interno"])
    out.append(f'<text x="{x + 10}" y="{372}" font-size="11" fill="#2e8b57">Subred privada · aplicaciones</text>')
    box(x + 10, 378, 310, 100, ["Amazon EKS · nodos Graviton", "Karpenter · Istio sidecar/ambient", "BFFs + microservicios (≥ 1 réplica por AZ)", "PodDisruptionBudget · topology spread"], "cmp")
    out.append(f'<text x="{x + 10}" y="{503}" font-size="11" fill="#2e8b57">Subred privada · datos</text>')
    aur = "Aurora Writer" if i == 0 else "Aurora Reader"
    red = "Redis primario" if i == 0 else "Redis réplica"
    box(x + 10, 510, 150, 56, [aur, "PostgreSQL"], "cmp")
    box(x + 170, 510, 150, 56, [red, "ElastiCache"], "cmp")
    box(x + 10, 576, 150, 56, [f"MSK broker {i + 1}", "Kafka"], "cmp")
    box(x + 170, 576, 150, 56, ["Debezium" if i == 0 else "Workers", "MSK Connect"], "cmp")
    out.append(f'<text x="{x + 165}" y="{660}" text-anchor="middle" font-size="11" fill="#555">Aurora: 6 copias en 3 AZ · failover &lt; 30 s</text>')
arrow([(570, 204), (570, 225)])
zone(40, 740, 1060, 165, "Servicios regionales gestionados", "#ff9900", "#fffaf2", "6 4", 1.5)
reg = [("DynamoDB", "audit_log · Global Table", "PITR"), ("Amazon S3", "Object Lock · SPA", "evidencias"),
       ("Amazon ECR", "imágenes firmadas", "escaneo Inspector"), ("KMS · Secrets Mgr", "CMK multi-región", "rotación auto"),
       ("AMP · AMG", "CloudWatch · X-Ray", "OpenSearch"), ("EKS control plane", "gestionado · 3 AZ", "API privada")]
for i, (a, b, c) in enumerate(reg):
    box(55 + i * 174, 770, 162, 120, [a, b, c])

# --- Región DR ---
zone(1260, 120, 620, 800, "Región DR us-east-2 — WARM STANDBY", "#5b7a99", "#f7f9fb", "8 4")
box(1400, 150, 340, 54, ["Amazon API Gateway (regional)", "desplegado y probado · sin tráfico"], "dr", dash=True)
arrow([(1120, 51), (1570, 51), (1570, 150)], "failover (ARC)", dash=True, lx=1440, ly=44)
zone(1280, 225, 580, 500, "VPC 10.20.0.0/16 · 3 AZ (misma topología)", "#2e8b57", "#ffffff")
dr = [("EKS (3 AZ) · capacidad mínima", "ArgoCD sincroniza las mismas versiones · escala con Karpenter/HPA"),
      ("Aurora Global Database (secundaria)", "solo lectura · RPO ≈ 1 s · promoción gestionada < 1 min"),
      ("ElastiCache Global Datastore", "secundario · promoción a primario"),
      ("Amazon MSK", "tópicos replicados con MSK Replicator"),
      ("NAT · NLB interno · VPC Endpoints", "pre-aprovisionados")]
for i, (a, b) in enumerate(dr):
    box(1300, 255 + i * 92, 540, 74, [a, b], "dr", dash=True)
zone(1280, 740, 580, 165, "Servicios regionales (réplicas)", "#5b7a99", "#ffffff", "6 4", 1.5)
for i, (a, b) in enumerate([("DynamoDB", "réplica Global Table"), ("Amazon S3", "Cross-Region Replication"), ("KMS / ECR", "llaves y repos replicados")]):
    box(1295 + i * 190, 770, 175, 120, [a, b], "dr", dash=True)

# --- Replicación entre regiones ---
for y, lab in [(384, "Aurora Global DB"), (476, "Global Datastore"), (568, "MSK Replicator"), (830, "Global Tables · S3 CRR")]:
    arrow([(1100, y), (1300 if y < 700 else 1295, y)], lab, color="#c76b00", width=2.2)

# --- Red híbrida y on-premise ---
zone(20, 950, 1100, 140, "Red híbrida", "#ff9900", "#fffaf2", "6 4")
box(50, 985, 300, 80, ["Transit Gateway", "+ Direct Connect Gateway", "segmentación por tablas de rutas"])
box(410, 985, 330, 80, ["2 × AWS Direct Connect 1 Gbps", "ubicaciones distintas · escalable a 10 Gbps", "BGP con BFD · cifrado IPsec"])
box(800, 985, 290, 80, ["Site-to-Site VPN IPsec", "respaldo automático (BGP)"])
arrow([(350, 1025), (410, 1025)])
arrow([(200, 920), (200, 985)])
arrow([(1570, 920), (1570, 935), (1100, 935), (1100, 950)], "DR también conectada", lx=1300, ly=948)
zone(20, 1110, 1100, 140, "Centro de datos BP (on-premise)", "#5b7a99", "#f2f4f7", "6 4")
box(300, 1150, 260, 70, ["Core Bancario", "sistema de registro"], "ex")
box(620, 1150, 260, 70, ["Sistema Complementario", "detalle del cliente"], "ex")
arrow([(575, 1065), (575, 1100), (430, 1100), (430, 1150)])
arrow([(575, 1100), (750, 1100), (750, 1150)])

# --- Cuentas de seguridad ---
zone(1260, 950, 620, 300, "Cuentas Security / Log Archive (AWS Organizations · Control Tower)", "#c0392b", "#fdf6f5", "6 4")
for i, (a, b) in enumerate([("CloudTrail (organización)", "inmutable en S3 Object Lock"), ("GuardDuty · Security Hub", "Inspector · Macie · Detective"),
                            ("AWS Config + SCPs", "guardrails preventivos y detectivos"), ("IAM Identity Center", "acceso federado · mínimo privilegio")]):
    box(1280 + (i % 2) * 300, 990 + (i // 2) * 120, 280, 100, [a, b], "sec")

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
       f'font-family="Segoe UI, Arial, sans-serif"><defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" '
       f'markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#555b66"/></marker></defs>'
       f'<rect width="{W}" height="{H}" fill="#ffffff"/>' + "".join(out) + "</svg>")
OUT.write_text(svg, encoding="utf-8")
print("ok", OUT.name)
