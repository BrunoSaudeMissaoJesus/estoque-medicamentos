import streamlit as st
import pandas as pd
from datetime import datetime

# Configuração para Celular
st.set_page_config(page_title="Estoque de Remédios", layout="centered")

# Estilo para os botões e tabelas
st.markdown("""<style> .stButton>button { width: 100%; } </style>""", unsafe_allow_html=True)

# Criar base de dados se não existir
if 'estoque_dados' not in st.session_state:
    st.session_state.estoque_dados = pd.DataFrame(columns=['Remédio', 'Área', 'Qtd', 'Validade', 'Data_Triagem'])

st.title("🏥 Controle de Medicação")

# --- CADASTRO ---
with st.expander("➕ Adicionar Novo / Receber Entrega"):
    with st.form("entrada"):
        nome = st.text_input("Nome do Medicamento")
        area = st.selectbox("Destino da Triagem:", [
            "Estoque Alto (Reposição)", 
            "Estoque Baixo (Uso Diário)", 
            "Estoque Extra (Emergência)", 
            "Caixa Azul (Psicotrópicos)", 
            "Caixa Preta (Geral)"
        ])
        qtd = st.number_input("Quantidade", min_value=1, step=1)
        validade = st.date_input("Data de Validade")
        
        if st.form_submit_button("Registrar no Sistema"):
            novo_item = pd.DataFrame([[nome, area, qtd, str(validade), datetime.now().strftime('%d/%m/%Y')]], 
                                    columns=['Remédio', 'Área', 'Qtd', 'Validade', 'Data_Triagem'])
            st.session_state.estoque_dados = pd.concat([st.session_state.estoque_dados, novo_item], ignore_index=True)
            st.success("Cadastrado com sucesso!")

# --- ABAS DE VISUALIZAÇÃO ---
tab1, tab2, tab3 = st.tabs(["💊 Diário / Caixas", "📦 Reposição", "💾 Backup"])

with tab1:
    st.subheader("Uso Imediato")
    filtro_diario = st.session_state.estoque_dados[st.session_state.estoque_dados['Área'].isin(["Estoque Baixo (Uso Diário)", "Caixa Azul (Psicotrópicos)", "Caixa Preta (Geral)"])]
    if not filtro_diario.empty:
        st.dataframe(filtro_diario, hide_index=True)
    else:
        st.info("Nenhum item no estoque de uso diário.")

with tab2:
    st.subheader("Estoque de Reserva")
    filtro_alto = st.session_state.estoque_dados[st.session_state.estoque_dados['Área'].isin(["Estoque Alto (Reposição)", "Estoque Extra (Emergência)"])]
    if not filtro_alto.empty:
        st.dataframe(filtro_alto, hide_index=True)
    else:
        st.info("Reserva vazia. Reponha pelo Estoque Alto.")

with tab3:
    st.subheader("Segurança dos Dados")
    csv = st.session_state.estoque_dados.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Baixar Arquivo de Backup", data=csv, file_name="backup_estoque.csv", mime="text/csv")
    
    st.divider()
    upload = st.file_uploader("📤 Restaurar Backup", type="csv")
    if upload and st.button("Confirmar Importação"):
        st.session_state.estoque_dados = pd.read_csv(upload)
        st.rerun()

