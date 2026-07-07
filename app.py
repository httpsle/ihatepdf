import io
import time
import zipfile

import pypdf
import streamlit as st

# ======================================================
# CONFIGURAÇÃO DA PÁGINA
# ======================================================

st.set_page_config(
    page_title="ihatepdf - Mesclador ZX/YY",
    page_icon="📄",
    layout="centered"
)

# ======================================================
# SESSION STATE
# ======================================================

if "yy_key" not in st.session_state:
    st.session_state.yy_key = 0

if "zx_key" not in st.session_state:
    st.session_state.zx_key = 0

# ======================================================
# CABEÇALHO
# ======================================================

st.title("📄 ihatepdf")

st.subheader("Mesclador ZX / YY")

st.write(
    "Anexa automaticamente um PDF principal (YY) ao final de vários PDFs (ZX)."
)

# ======================================================
# UPLOADS
# ======================================================

yy_file = st.file_uploader(
    "📌 PDF Principal (YY)",
    type=["pdf"],
    key=f"yy_{st.session_state.yy_key}",
)

zx_files = st.file_uploader(
    "📂 PDFs Originais (ZX)",
    type=["pdf"],
    accept_multiple_files=True,
    key=f"zx_{st.session_state.zx_key}",
)

# ======================================================
# CONFIGURAÇÕES
# ======================================================

sufixo = st.text_input(
    "Sufixo dos arquivos",
    value="_MAI"
)

# ======================================================
# INFORMAÇÕES
# ======================================================

if zx_files:

    tamanho_total = sum(f.size for f in zx_files) / (1024 * 1024)

    st.info(
        f"""
**Arquivos enviados:** {len(zx_files)}

**Tamanho total:** {tamanho_total:.2f} MB
"""
    )

# ======================================================
# PROCESSAR
# ======================================================

if st.button("🚀 Mesclar PDFs", use_container_width=True):

    if yy_file is None:

        st.error("Selecione o PDF Principal.")

    elif len(zx_files) == 0:

        st.error("Selecione pelo menos um PDF ZX.")

    else:

        inicio = time.time()

        progress = st.progress(0)

        yy_pdf = pypdf.PdfReader(io.BytesIO(yy_file.read()))

        zip_buffer = io.BytesIO()

        with zipfile.ZipFile(
            zip_buffer,
            "w",
            compression=zipfile.ZIP_DEFLATED,
        ) as zip_file:

            total = len(zx_files)

            for indice, zx in enumerate(zx_files):

                zx_pdf = pypdf.PdfReader(io.BytesIO(zx.read()))

                writer = pypdf.PdfWriter()

                # ZX
                for page in zx_pdf.pages:
                    writer.add_page(page)

                # YY
                for page in yy_pdf.pages:
                    writer.add_page(page)

                output = io.BytesIO()

                writer.write(output)

                nome = zx.name.rsplit(".", 1)[0]
                nome_final = f"{nome}{sufixo}.pdf"

                zip_file.writestr(
                    nome_final,
                    output.getvalue()
                )

                progress.progress((indice + 1) / total)

        fim = time.time()

        st.success(
            f"""
✅ Processo concluído!

Arquivos gerados: **{len(zx_files)}**

Tempo: **{fim-inicio:.2f} segundos**
"""
        )

        st.download_button(
            "📦 Baixar Todos (ZIP)",
            zip_buffer.getvalue(),
            file_name="PDFs_Mesclados.zip",
            mime="application/zip",
            use_container_width=True,
        )

# ======================================================
# BOTÕES DE LIMPEZA
# ======================================================

col1, col2 = st.columns(2)

with col1:

    if st.button(
        "🗑 Limpar PDFs ZX",
        use_container_width=True
    ):
        st.session_state.zx_key += 1
        st.rerun()

with col2:

    if st.button(
        "♻ Limpar Tudo",
        use_container_width=True
    ):
        st.session_state.yy_key += 1
        st.session_state.zx_key += 1
        st.rerun()
