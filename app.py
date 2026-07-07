import io
import pypdf
import streamlit as st

st.set_page_config(
    page_title="Mesclador ZX/YY",
    page_icon="📄",
    layout="centered"
)

st.title("📄 Mesclador ZX / YY")
st.write(
    "Faça upload do PDF principal (YY) e dos PDFs originais (ZX). "
    "O sistema adicionará o PDF YY ao final de cada PDF ZX."
)

yy_file = st.file_uploader(
    "Arquivo Principal (YY)",
    type=["pdf"]
)

zx_files = st.file_uploader(
    "Arquivos Originais (ZX)",
    type=["pdf"],
    accept_multiple_files=True
)

sufixo = st.text_input(
    "Sufixo dos arquivos finais",
    value="_MAI"
)

if st.button("Mesclar PDFs", use_container_width=True):

    if yy_file is None:
        st.error("Selecione o arquivo principal (YY).")

    elif not zx_files:
        st.error("Selecione pelo menos um arquivo ZX.")

    else:

        yy_bytes = yy_file.read()
        yy_pdf = pypdf.PdfReader(io.BytesIO(yy_bytes))

        st.success("Mesclagem concluída!")

        for zx_file in zx_files:

            zx_pdf = pypdf.PdfReader(io.BytesIO(zx_file.read()))
            writer = pypdf.PdfWriter()

            for page in zx_pdf.pages:
                writer.add_page(page)

            for page in yy_pdf.pages:
                writer.add_page(page)

            output = io.BytesIO()
            writer.write(output)

            nome_base = zx_file.name.rsplit(".", 1)[0]
            nome_final = f"{nome_base}{sufixo}.pdf"

            st.download_button(
                label=f"⬇️ Baixar {nome_final}",
                data=output.getvalue(),
                file_name=nome_final,
                mime="application/pdf",
                use_container_width=True
            )