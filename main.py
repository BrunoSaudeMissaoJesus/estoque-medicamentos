import streamlit as st
import pandas as pd
from datetime import datetime
import uuid

# Configuração para Celular
st.set_page_config(page_title="Gestão de Medicamentos Idosos", layout="centered")

# Estilo para botões mobile
st.markdown("""<style> .stButton>button { width: 100%; height: 3em; } </style>""", unsafe_allow_html=True)

# Inicializar banco de dados
if 'estoque_dados' not in st.session_state:
    st.session_state.estoque_dados = pd.DataFrame(columns=['id', 'Idoso', 'Remédio', 'Área', 'Qtd', 'Validade', 'Data_Triagem'])

st.title("🏥 Gestão de Medicamentos")

# --- CADASTRO ---
with st.expander("➕ Receber Nova Entrega (Cadastro)"):
    with st.form("entrada"):
        idoso_nome = st.text_input("Nome do Idoso")
        nome_med = st.text_input("Nome do Medicamento")
        area_dest = st.selectbox("Área de Triagem:", [
            "Estoque Alto (Reposição)", 
            "Estoque Baixo (Uso Diário)", 
            "Estoque Extra (Emergência)", 
            "Caixa Azul (Psicotrópicos)", 
            "Caixa Preta (Geral)"
        ])
        qtd_total = st.number_input("Quantidade Recebida", min_value=1, step=1)
        val_med = st.date_input("Data de Validade")
        
        if st.form_submit_button("Registrar Entrada"):
            novo_id = str(uuid.uuid4())[:8]
            novo_item = pd.DataFrame([[novo_id, idoso_nome, nome_med, area_dest, qtd_total, str(val_med), datetime.now().strftime('%d/%m/%Y')]], 
                                    columns=['id', 'Idoso', 'Remédio', 'Área', 'Qtd', 'Validade', 'Data_Triagem'])
            st.session_state.estoque_dados = pd.concat([st.session_state.estoque_dados, novo_item], ignore_index=True)
            st.success(f"Registrado: {nome_med} para {idoso_nome}")

# --- ABAS ---
tab1, tab2, tab3 = st.tabs(["💊 Áreas de Uso", "🔄 Movimentar/Repor", "💾 Backup"])

with tab1:
    st.subheader("Uso Diário e Caixas")
    # Filtro para áreas de uso imediato
    df_uso = st.session_state.estoque_dados[st.session_state.estoque_dados['Área'].isin(["Estoque Baixo (Uso Diário)", "Caixa Azul (Psicotrópicos)", "Caixa Preta (Geral)"])]
    if not df_uso.empty:
        for idoso in df_uso['Idoso'].unique():
            with st.container():
                st.info(f"👴 Idoso: {idoso}")
                st.table(df_uso[df_uso['Idoso'] == idoso][['Remédio', 'Área', 'Qtd']])
    else:
        st.write("Sem itens para uso diário.")

with tab2:
    st.subheader("Movimentar Estoque Alto ➡️ Baixo")
    
    # Filtro apenas para o que está no estoque alto ou extra
    df_reserva = st.session_state.estoque_dados[st.session_state.estoque_dados['Área'].isin(["Estoque Alto (Reposição)", "Estoque Extra (Emergência)"])]
    
    if not df_reserva.empty:
        # Criar uma lista legível para o seletor
        opcoes = df_reserva.apply(lambda x: f"{x['Idoso']} - {x['Remédio']} ({x['Qtd']} un) - ID:{x['id']}", axis=1).tolist()
        escolha = st.selectbox("Selecione o item para retirar da reserva:", opcoes)
        
        # Pegar o ID da escolha
        id_selecionado = escolha.split("ID:")[1]
        item_origem = df_reserva[df_reserva['id'] == id_selecionado].iloc[0]

        col_mov1, col_mov2 = st.columns(2)
        with col_mov1:
            qtd_para_mover = st.number_input("Qtd para mover:", min_value=1, max_value=int(item_origem['Qtd']))
        with col_mov2:
            novo_destino = st.selectbox("Mover para:", ["Estoque Baixo (Uso Diário)", "Caixa Azul (Psicotrópicos)", "Caixa Preta (Geral)"])

        if st.button("Confirmar Transferência"):
            # 1. Diminuir do Estoque Alto
            st.session_state.estoque_dados.loc[st.session_state.estoque_dados['id'] == id_selecionado, 'Qtd'] -= qtd_para_mover
            
            # 2. Criar ou somar no Estoque Baixo
            # Verificamos se já existe esse remédio desse idoso no destino
            mask_destino = (st.session_state.estoque_dados['Idoso'] == item_origem['Idoso']) & \
                           (st.session_state.estoque_dados['Remédio'] == item_origem['Remédio']) & \
                           (st.session_state.estoque_dados['Área'] == novo_destino)
            
            if mask_destino.any():
                st.session_state.estoque_dados.loc[mask_destino, 'Qtd'] += qtd_para_mover
            else:
                novo_mov = pd.DataFrame([[str(uuid.uuid4())[:8], item_origem['Idoso'], item_origem['Remédio'], novo_destino, qtd_para_mover, item_origem['Validade'], datetime.now().strftime('%d/%m/%Y')]], 
                                       columns=['id', 'Idoso', 'Remédio', 'Área', 'Qtd', 'Validade', 'Data_Triagem'])
                st.session_state.estoque_dados = pd.concat([st.session_state.estoque_dados, novo_mov], ignore_index=True)
            
            # Limpar itens com quantidade zero
            st.session_state.estoque_dados = st.session_state.estoque_dados[st.session_state.estoque_dados['Qtd'] > 0]
            st.success("Transferência realizada!")
            st.rerun()
            
        st.divider()
        st.write("**Itens Atuais na Reserva:**")
        st.dataframe(df_reserva[['Idoso', 'Remédio', 'Qtd', 'Área']], hide_index=True)
    else:
        st.warning("Não há medicamentos no Estoque Alto para movimentar.")

with tab3:
    st.subheader("Segurança")
    csv = st.session_state.estoque_dados.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Baixar Backup", data=csv, file_name=f"backup_meds_{datetime.now().strftime('%d_%m')}.csv", mime="text/csv")
    
    upload = st.file_uploader("📤 Restaurar Backup", type="csv")
    if upload and st.button("Confirmar"):
        st.session_state.estoque_dados = pd.read_csv(upload)
        st.rerun()
