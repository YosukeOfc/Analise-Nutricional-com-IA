import streamlit as st
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from PIL import Image
import io

MODEL = "gemini-3.1-flash-lite"

# ── Schema ────────────────────────────────────────────────────────────────────
class Refeicao(BaseModel):
    nome: str = Field(description="Prato identificado na foto")
    calorias: int = Field(description="Quantidade de calorias do prato")
    proteinas: float = Field(description="Quantidade de proteinas do prato")
    carboidratos: float = Field(description="Quantidade de carboidratos do prato")
    gorduras: float = Field(description="Quantidade de gorduras do prato")
    vegetariano: bool = Field(description="Se o prato é vegetariano")
    vegano: bool = Field(description="Se o prato é vegano")
    gluten_free: bool = Field(description="Se o prato é sem glúten")
    alergicos: list[str] = Field(description="Lista de alergicos")
    tipo_cozinha: str = Field(description="Tipo de cozinha")
    score_saude: int = Field(description="Score de saúde entre 1 e 5 sobre a certeza na identificação do prato")


# class RefeicaoIngles(BaseModel):
#     name: str = Field(description="Identified dish in the photo")
#     calories: int = Field(description="Number of calories in the dish")
#     protein: float = Field(description="Amount of protein in the dish")
#     carbohydrates: float = Field(description="Amount of carbohydrates in the dish")
#     fats: float = Field(description="Amount of fats in the dish")
#     vegetarian: bool = Field(description="Whether the dish is vegetarian")
#     vegan: bool = Field(description="Whether the dish is vegan")
#     gluten_free: bool = Field(description="Whether the dish is gluten free")
#     allergens: list[str] = Field(description="List of allergens")
#     cuisine_type: str = Field(description="Type of cuisine")
#     health_score: int = Field(description="Health score between 1 and 5 about the certainty in the identification of the dish")
# Esse reifeicao em ingles permanecera no codigo em comentario, não em uso! Não exclua!


# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="🍽️ Análise Nutricional com IA",
    page_icon="🥗",
    layout="centered",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── background ── */
.stApp {
    background: linear-gradient(160deg, #0d0d0f 0%, #111318 50%, #0a0a0c 100%);
    min-height: 100vh;
}

/* ── hero header ── */
.hero {
    text-align: center;
    padding: 2.5rem 1rem 1.5rem;
}
.hero h1 {
    font-size: 2.6rem;
    font-weight: 800;
    background: linear-gradient(90deg, #f7971e, #ffd200, #f7971e);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0.4rem;
}
.hero p {
    color: #9ca3af;
    font-size: 1rem;
    font-weight: 400;
}

/* ── tabs styling ── */
[data-testid="stTabs"] [data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.04);
    border-radius: 14px;
    padding: 4px;
    gap: 4px;
    border: 1px solid rgba(255,255,255,0.07);
}
[data-testid="stTabs"] [data-baseweb="tab"] {
    background: transparent;
    border-radius: 10px;
    color: #9ca3af;
    font-weight: 600;
    font-size: 0.9rem;
    padding: 0.55rem 1.4rem;
    transition: all 0.2s;
}
[data-testid="stTabs"] [aria-selected="true"] {
    background: linear-gradient(135deg, #f7971e, #ffd200) !important;
    color: #111318 !important;
}

/* ── section titles ── */
.section-title {
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #ffd200;
    margin: 2rem 0 0.8rem;
}

/* ── dish name card ── */
.dish-card {
    background: linear-gradient(135deg, rgba(247,151,30,0.18), rgba(255,210,0,0.10));
    border: 1px solid rgba(255,210,0,0.25);
    border-radius: 18px;
    padding: 1.4rem 1.8rem;
    margin-bottom: 1.4rem;
}
.dish-card .dish-name {
    font-size: 1.7rem;
    font-weight: 700;
    color: #fff;
    margin: 0 0 0.2rem;
}
.dish-card .dish-cuisine {
    font-size: 0.9rem;
    color: #ffd200;
    font-weight: 500;
}

/* ── macro cards ── */
.macro-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    margin-bottom: 1.4rem;
}
.macro-card {
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px;
    padding: 1.1rem 0.6rem;
    text-align: center;
    transition: transform 0.2s, background 0.2s;
}
.macro-card:hover {
    transform: translateY(-3px);
    background: rgba(255,255,255,0.12);
}
.macro-card .macro-icon { font-size: 1.6rem; }
.macro-card .macro-value {
    font-size: 1.3rem;
    font-weight: 700;
    color: #fff;
    margin: 0.3rem 0 0;
}
.macro-card .macro-unit {
    font-size: 0.7rem;
    color: #6b7280;
    font-weight: 500;
}
.macro-card .macro-label {
    font-size: 0.75rem;
    color: #9ca3af;
    margin-top: 0.1rem;
}

/* ── badge row ── */
.badge-row {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    margin-bottom: 1.4rem;
}
.badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 0.45rem 1rem;
    border-radius: 999px;
    font-size: 0.82rem;
    font-weight: 600;
}
.badge-yes {
    background: rgba(34, 197, 94, 0.15);
    border: 1px solid rgba(34, 197, 94, 0.4);
    color: #4ade80;
}
.badge-no {
    background: rgba(239, 68, 68, 0.12);
    border: 1px solid rgba(239, 68, 68, 0.35);
    color: #f87171;
}
.badge-warn {
    background: rgba(234, 179, 8, 0.13);
    border: 1px solid rgba(234, 179, 8, 0.35);
    color: #facc15;
}

/* ── allergen section ── */
.allergen-box {
    background: rgba(234, 179, 8, 0.08);
    border: 1px solid rgba(234, 179, 8, 0.3);
    border-radius: 14px;
    padding: 1rem 1.4rem;
}
.allergen-box .allergen-header {
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #facc15;
    margin-bottom: 0.6rem;
}
.allergen-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}
.allergen-tag {
    background: rgba(234,179,8,0.15);
    border: 1px solid rgba(234,179,8,0.3);
    color: #fde68a;
    padding: 0.3rem 0.8rem;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 500;
}
.allergen-none {
    background: rgba(34,197,94,0.09);
    border: 1px solid rgba(34,197,94,0.3);
    border-radius: 14px;
    padding: 0.9rem 1.4rem;
    color: #4ade80;
    font-size: 0.88rem;
    font-weight: 500;
}

/* ── image border ── */
[data-testid="stImage"] img {
    border-radius: 18px;
    border: 1px solid rgba(255,255,255,0.1);
}

/* ── camera widget ── */
[data-testid="stCameraInput"] label {
    color: #9ca3af !important;
    font-size: 0.95rem;
}
[data-testid="stCameraInput"] video {
    border-radius: 16px;
}

/* ── uploader label fix ── */
[data-testid="stFileUploader"] label {
    color: #9ca3af !important;
    font-size: 0.95rem;
}

/* ── spinner text ── */
[data-testid="stSpinner"] p { color: #9ca3af; }

/* ── hide streamlit branding ── */
#MainMenu, footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>🥗 Análise Nutricional com IA</h1>
    <p>Capture ou envie uma foto do seu prato e o Gemini identifica as informações nutricionais.</p>
</div>
""", unsafe_allow_html=True)


# ── Função de análise (reutilizada pelas duas abas) ───────────────────────────
def analisar_e_exibir(imagem: Image.Image):
    """Chama o Gemini e renderiza os resultados com o layout premium."""

    st.image(imagem, use_container_width=True)

    with st.spinner("✨ Analisando com Gemini..."):
        # ── BORA CHAMAR A IA RAPAZIADA ────────────────────────────────────────
        api_key = st.secrets["GEMINI_API_KEY"]
        client = genai.Client(api_key=api_key)

        resposta = client.models.generate_content(
            model=MODEL,
            contents=[
                imagem,
                "Extraia os dados nutricionais e informações deste prato de comida.",
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=Refeicao,
            ),
        )

        refeicao = resposta.parsed

    # ── Exibição dos dados (sem score_saude) ──────────────────────────────────

    # Nome do prato
    st.markdown(f"""
    <div class="dish-card">
        <div class="dish-name">🍴 {refeicao.nome}</div>
        <div class="dish-cuisine">🌍 {refeicao.tipo_cozinha}</div>
    </div>
    """, unsafe_allow_html=True)

    # Macros
    st.markdown('<div class="section-title">📊 Informações Nutricionais</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="macro-grid">
        <div class="macro-card">
            <div class="macro-icon">🔥</div>
            <div class="macro-value">{refeicao.calorias}</div>
            <div class="macro-unit">kcal</div>
            <div class="macro-label">Calorias</div>
        </div>
        <div class="macro-card">
            <div class="macro-icon">💪</div>
            <div class="macro-value">{refeicao.proteinas}</div>
            <div class="macro-unit">g</div>
            <div class="macro-label">Proteínas</div>
        </div>
        <div class="macro-card">
            <div class="macro-icon">🌾</div>
            <div class="macro-value">{refeicao.carboidratos}</div>
            <div class="macro-unit">g</div>
            <div class="macro-label">Carboidratos</div>
        </div>
        <div class="macro-card">
            <div class="macro-icon">🧈</div>
            <div class="macro-value">{refeicao.gorduras}</div>
            <div class="macro-unit">g</div>
            <div class="macro-label">Gorduras</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Características
    veg_badge   = '<span class="badge badge-yes">🥦 Vegetariano</span>'  if refeicao.vegetariano else '<span class="badge badge-no">🥩 Não Vegetariano</span>'
    vegan_badge = '<span class="badge badge-yes">🌱 Vegano</span>'        if refeicao.vegano      else '<span class="badge badge-no">🚫 Não Vegano</span>'
    gluten_badge= '<span class="badge badge-yes">✅ Sem Glúten</span>'   if refeicao.gluten_free else '<span class="badge badge-warn">⚠️ Contém Glúten</span>'

    st.markdown('<div class="section-title">🏷️ Características</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="badge-row">
        {veg_badge}
        {vegan_badge}
        {gluten_badge}
    </div>
    """, unsafe_allow_html=True)

    # Alérgenos
    st.markdown('<div class="section-title">⚠️ Alérgenos</div>', unsafe_allow_html=True)
    if refeicao.alergicos:
        tags = "".join(f'<span class="allergen-tag">{a}</span>' for a in refeicao.alergicos)
        st.markdown(f"""
        <div class="allergen-box">
            <div class="allergen-header">⚠️ Alérgenos identificados</div>
            <div class="allergen-tags">{tags}</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown('<div class="allergen-none">✅ Nenhum alérgeno identificado.</div>', unsafe_allow_html=True)


# ── Abas ─────────────────────────────────────────────────────────────────────
tab_camera, tab_upload = st.tabs(["📸  Câmera", "📤  Upload"])

# ── Aba Câmera ────────────────────────────────────────────────────────────────
with tab_camera:
    foto = st.camera_input("Aponte para o prato e tire uma foto")

    if foto is not None:
        imagem_camera = Image.open(foto)
        analisar_e_exibir(imagem_camera)

# ── Aba Upload ────────────────────────────────────────────────────────────────
with tab_upload:
    uploaded_file = st.file_uploader(
        "📷  Arraste ou selecione uma imagem do prato",
        type=["png", "jpg", "jpeg", "webp"],
        help="Formatos aceitos: PNG, JPG, JPEG, WEBP",
    )

    if uploaded_file is not None:
        imagem_upload = Image.open(uploaded_file)
        analisar_e_exibir(imagem_upload)