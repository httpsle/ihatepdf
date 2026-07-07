import io
import zipfile
import time

import pypdf
import streamlit as st

st.set_page_config(
    page_title="ihatepdf - Mesclador ZX/YY",
    page_icon="📄",
    layout="centered"
)

st.title("📄 ihatepdf")
st.subheader("Mesclador ZX / YY")

st.write(
    "Anexa automaticamente um PDF principal (YY) ao final de vários PDFs (ZX)."
)

# -------------------------
# Uploads
# -------------------------

yy_file = st.file_uploader(
    "📌 PDF Principal (YY)",
    type="pdf"
)

zx_files = st.file_uploader(
    "📂 PDFs Originais (ZX)",
    type="pdf",
    accept_multiple_files=True
)

sufixo = st.text_input(
    "Sufixo dos arquivos",
    value="_MAI"
)

# -------------------------
# Informações
# -------------------------

if zx_files:

    total_mb = sum(f.size for f in zx_files) / (1024 * 1024)

    st.info(
        f"""
Arquivos enviados: **{len(zx_files)}**

Tamanho total: **{total_mb:.2f} MB**
"""
    )

# -------------------------
# Botão principal
# -------------------------

if st.button("🚀 Mesclar PDFs", use_container_width=True):

    if yy_file is None:
        st.error("Selecione o PDF Principal.")

    elif not zx_files:
        st.error("Selecione pelo menos um PDF ZX.")

    else:

        inicio = time.time()

        progress = st.progress(0)

        yy_pdf = pypdf.PdfReader(io.BytesIO(yy_file.read()))

        zip_buffer = io.BytesIO()

        with zipfile.ZipFile(
            zip_buffer,
            "w",
            zipfile.ZIP_DEFLATED
        ) as zip_file:

            total = len(zx_files)

            for indice, zx_file in enumerate(zx_files):

                zx_pdf = pypdf.PdfReader(io.BytesIO(zx_file.read()))

                writer = pypdf.PdfWriter()

                for page in zx_pdf.pages:
                    writer.add_page(page)

                for page in yy_pdf.pages:
                    writer.add_page(page)

                output = io.BytesIO()

                writer.write(output)

                nome = zx_file.name.rsplit(".", 1)[0]

                nome += sufixo + ".pdf"

                zip_file.writestr(
                    nome,
                    output.getvalue()
                )

                progress.progress((indice + 1) / total)

        tempo = time.time() - inicio

        st.success(
            f"""
✅ Processamento concluído!

Arquivos gerados: **{len(zx_files)}**

Tempo: **{tempo:.2f} segundos**
"""
        )

        st.download_button(
            "📦 Baixar Todos (ZIP)",
            zip_buffer.getvalue(),
            file_name="PDFs_Mesclados.zip",
            mime="application/zip",
            use_container_width=True
        )

# -------------------------
# Limpar
# -------------------------

if st.button("🗑 Limpar Arquivos", use_container_width=True):
    st.rerun()
