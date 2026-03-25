import streamlit as st
import json
import io
import base64
import zipfile
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.units import cm


# ─────────────────────────────────────────────
# PDF generation
# ─────────────────────────────────────────────

def create_pdf_bytes(
    json_data,
    font_size: float,
    indent: int,
    left_margin: float,
    right_margin: float,
    top_margin: float,
    bottom_margin: float,
) -> bytes:
    buffer = io.BytesIO()
    pretty_json = json.dumps(json_data, indent=indent, ensure_ascii=False)

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=left_margin * cm,
        rightMargin=right_margin * cm,
        topMargin=top_margin * cm,
        bottomMargin=bottom_margin * cm,
    )

    styles = getSampleStyleSheet()
    code_style = ParagraphStyle(
        "Code",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=font_size,
        leading=font_size * 1.35,
        leftIndent=0.3 * cm,
        rightIndent=0.3 * cm,
        wordWrap="CJK",
    )

    elements = []
    for line in pretty_json.splitlines():
        safe = (
            line.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
        )
        elements.append(Paragraph(safe, code_style))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()


# ─────────────────────────────────────────────
# PDF preview
# ─────────────────────────────────────────────

def embed_pdf(pdf_bytes: bytes, height: int) -> None:
    b64 = base64.b64encode(pdf_bytes).decode()
    st.markdown(
        f'<iframe src="data:application/pdf;base64,{b64}" '
        f'width="100%" height="{height}px" type="application/pdf"></iframe>',
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────
# Streamlit UI
# ─────────────────────────────────────────────

st.set_page_config(page_title="JSON → PDF", layout="wide", page_icon="📄")
st.title("JSON → PDF Generator")
st.caption("Importe tes fichiers JSON, ajuste les paramètres, vérifie l'aperçu et télécharge.")

# ── Sidebar: parameters ──────────────────────
with st.sidebar:
    st.header("⚙️ Paramètres PDF")

    font_size = st.slider("Taille police (pt)", min_value=4, max_value=14, value=7, step=1,
                          help="Réduis si des lignes disparaissent par manque de place verticale")

    indent = st.slider("Indentation JSON", min_value=1, max_value=8, value=2, step=1,
                       help="Indentation utilisée pour le pretty-print JSON")

    st.subheader("Marges (cm)")
    col1, col2 = st.columns(2)
    with col1:
        left_margin  = st.number_input("Gauche",  min_value=0.2, max_value=5.0, value=2.0, step=0.1)
        top_margin   = st.number_input("Haut",    min_value=0.2, max_value=5.0, value=2.0, step=0.1)
    with col2:
        right_margin  = st.number_input("Droite", min_value=0.2, max_value=5.0, value=2.0, step=0.1)
        bottom_margin = st.number_input("Bas",    min_value=0.2, max_value=5.0, value=2.0, step=0.1)

    st.subheader("Aperçu")
    preview_height = st.slider("Hauteur aperçu (px)", min_value=300, max_value=1200, value=650, step=50)

    st.divider()
    st.info(
        "💡 **Si des lignes disparaissent :**\n"
        "- Réduis la taille de police\n"
        "- Réduis les marges\n"
        "- Réduis l'indentation"
    )


# ── File uploader ────────────────────────────
uploaded_files = st.file_uploader(
    "Importe tes fichiers JSON",
    type="json",
    accept_multiple_files=True,
    help="Sélectionne un ou plusieurs fichiers .json",
)

if not uploaded_files:
    st.info("← Importe des fichiers JSON pour commencer.")
    st.stop()

st.success(f"**{len(uploaded_files)}** fichier(s) chargé(s)")

# Show a quick summary of uploaded files
with st.expander("Résumé des fichiers importés", expanded=False):
    for f in uploaded_files:
        f.seek(0)
        try:
            data = json.load(f)
            count = len(data) if isinstance(data, list) else "N/A"
            st.write(f"- **{f.name}** — {count} enregistrements")
        except Exception as e:
            st.write(f"- **{f.name}** — ❌ JSON invalide: {e}")

# ── Generate button ──────────────────────────
if st.button("🚀 Générer les PDFs", type="primary", use_container_width=True):
    results = {}
    bar = st.progress(0, text="Génération en cours…")

    for i, file in enumerate(uploaded_files):
        file.seek(0)
        try:
            json_data = json.load(file)
            pdf_bytes = create_pdf_bytes(
                json_data,
                font_size=font_size,
                indent=indent,
                left_margin=left_margin,
                right_margin=right_margin,
                top_margin=top_margin,
                bottom_margin=bottom_margin,
            )
            count = len(json_data) if isinstance(json_data, list) else 1
            results[file.name] = {"bytes": pdf_bytes, "count": count, "error": None}
        except Exception as e:
            results[file.name] = {"bytes": None, "count": 0, "error": str(e)}

        bar.progress((i + 1) / len(uploaded_files), text=f"Traitement : {file.name}")

    bar.empty()
    st.session_state["results"] = results

    ok_count = sum(1 for r in results.values() if not r["error"])
    err_count = len(results) - ok_count
    if ok_count:
        st.success(f"✅ {ok_count} PDF(s) générés avec succès." + (f" ❌ {err_count} erreur(s)." if err_count else ""))
    else:
        st.error("Toutes les générations ont échoué.")


# ── Results: preview + download ──────────────
if "results" not in st.session_state or not st.session_state["results"]:
    st.stop()

results: dict = st.session_state["results"]
ok_results = {k: v for k, v in results.items() if not v["error"]}

st.divider()

# ── Download all as ZIP ──────────────────────
if len(ok_results) > 1:
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for fname, res in ok_results.items():
            pdf_name = fname.replace(".json", ".pdf")
            zf.writestr(pdf_name, res["bytes"])
    zip_buffer.seek(0)

    st.download_button(
        label=f"⬇️ Télécharger tous les PDFs ({len(ok_results)} fichiers) — ZIP",
        data=zip_buffer.getvalue(),
        file_name="pdfs.zip",
        mime="application/zip",
        use_container_width=True,
    )
    st.divider()

# ── Per-file preview ─────────────────────────
st.subheader("Aperçu et téléchargement par fichier")

for fname, res in results.items():
    pdf_name = fname.replace(".json", ".pdf")
    label = f"📄 {pdf_name}"
    if res["error"]:
        label += "  ❌"
    else:
        label += f"  ({res['count']} enregistrements)"

    with st.expander(label, expanded=True):
        if res["error"]:
            st.error(f"Erreur de génération : {res['error']}")
        else:
            embed_pdf(res["bytes"], preview_height)
            st.download_button(
                label=f"⬇️ Télécharger {pdf_name}",
                data=res["bytes"],
                file_name=pdf_name,
                mime="application/pdf",
                key=f"dl_{fname}",
            )
