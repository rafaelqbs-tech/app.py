import streamlit as st
import pandas as pd
import os
from datetime import datetime

# --- CONFIGURAÇÃO DE CAMINHOS ---
CAMINHO_PASTA = r"C:\Users\comer\OneDrive\Área de Trabalho\DOCS - COLABORADORES COMERCIAL\Rafael\Meu app financeiro"
ARQUIVO_CSV = os.path.join(CAMINHO_PASTA, "dados_financeiros.csv")
MESES_LISTA = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", 
               "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]

if not os.path.exists(CAMINHO_PASTA): os.makedirs(CAMINHO_PASTA)
if not os.path.exists(ARQUIVO_CSV):
    df_vazio = pd.DataFrame(columns=["Data", "Mês", "Descrição", "Valor", "Tipo", "Responsável", "Parcela", "Pago"])
    df_vazio.to_csv(ARQUIVO_CSV, index=False, encoding='utf-8-sig')

def carregar_dados():
    df = pd.read_csv(ARQUIVO_CSV)
    df["Pago"] = df["Pago"].astype(bool)
    return df

def salvar_dados(df_novo):
    df_novo.to_csv(ARQUIVO_CSV, index=False, encoding='utf-8-sig')

st.set_page_config(page_title="App Financeiro", layout="wide")

# --- COLUNA LATERAL ---
with st.sidebar:
    st.title("📌 MENU")
    mes_sel = st.selectbox("SELECIONAR MÊS", MESES_LISTA)
    
    st.divider()
    st.subheader("💰 ENTRADAS")
    with st.form("form_e", clear_on_submit=True):
        resp_e = st.selectbox("RESPONSÁVEL", ["Ana", "Rafael"])
        val_e = st.number_input("SALÁRIO (R$)", min_value=0.0, format="%.2f")
        if st.form_submit_button("SALVAR ENTRADA"):
            df_at = carregar_dados()
            n_e = pd.DataFrame([{"Data": datetime.now().strftime("%d/%m/%Y"), "Mês": mes_sel, "Descrição": "Salário", "Valor": val_e, "Tipo": "Receita", "Responsável": resp_e, "Parcela": "None", "Pago": True}])
            salvar_dados(pd.concat([df_at, n_e], ignore_index=True))
            st.rerun()

    st.divider()
    st.subheader("💸 DESPESAS")
    with st.form("form_d", clear_on_submit=True):
        user_d = st.selectbox("USUÁRIO", ["Ana", "Rafael", "Casa"])
        item_d = st.text_input("ITEM")
        val_d = st.number_input("VALOR (R$)", min_value=0.0, format="%.2f")
        tipo_d = st.radio("TIPO", ["Único", "Parcelado", "Gasto Fixo"])
        parc_d = st.number_input("PARCELAS", min_value=1, value=1)
        if st.form_submit_button("SALVAR DESPESA"):
            df_at = carregar_dados(); n_lin = []; m_idx = MESES_LISTA.index(mes_sel)
            if tipo_d == "Gasto Fixo":
                for i in range(m_idx, 12):
                    n_lin.append({"Data": datetime.now().strftime("%d/%m/%Y"), "Mês": MESES_LISTA[i], "Descrição": item_d, "Valor": val_d, "Tipo": "Despesa", "Responsável": user_d, "Parcela": "Fixo", "Pago": False})
            elif tipo_d == "Parcelado":
                for p in range(int(parc_d)):
                    idx = (m_idx + p) % 12
                    n_lin.append({"Data": datetime.now().strftime("%d/%m/%Y"), "Mês": MESES_LISTA[idx], "Descrição": item_d, "Valor": val_d, "Tipo": "Despesa", "Responsável": user_d, "Parcela": f"{p+1}/{int(parc_d)}", "Pago": False})
            else:
                n_lin.append({"Data": datetime.now().strftime("%d/%m/%Y"), "Mês": mes_sel, "Descrição": item_d, "Valor": val_d, "Tipo": "Despesa", "Responsável": user_d, "Parcela": "None", "Pago": False})
            salvar_dados(pd.concat([df_at, pd.DataFrame(n_lin)], ignore_index=True))
            st.rerun()

    st.divider()
    st.subheader("⚙️ CONFIGURAÇÃO")
    if st.checkbox("EXCLUIR ITENS"):
        df_ex = carregar_dados()
        itens_ex = st.multiselect("SELECIONE PARA APAGAR", df_ex.index, format_func=lambda x: f"{df_ex.loc[x, 'Mês']} - {df_ex.loc[x, 'Descrição']} (R$ {df_ex.loc[x, 'Valor']})")
        if st.button("❌ APAGAR SELECIONADOS"):
            salvar_dados(df_ex.drop(itens_ex))
            st.rerun()

# --- TELA PRINCIPAL ---
df = carregar_dados()
df_m = df[df["Mês"] == mes_sel].copy()

st.header(f"📊 RESUMO DO MÊS: {mes_sel.upper()}")
s_ana = df_m[(df_m["Responsável"] == "Ana") & (df_m["Tipo"] == "Receita")]["Valor"].sum()
s_rafa = df_m[(df_m["Responsável"] == "Rafael") & (df_m["Tipo"] == "Receita")]["Valor"].sum()
t_entrada = s_ana + s_rafa
t_despesa = df_m[df_m["Tipo"] == "Despesa"]["Valor"].sum()
saldo = t_entrada - t_despesa

# Métricas Principais
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("SALÁRIO ANA", f"R$ {s_ana:,.2f}")
c2.metric("SALÁRIO RAFA", f"R$ {s_rafa:,.2f}")
c3.metric("TOTAL ENTRADA", f"R$ {t_entrada:,.2f}")
c4.metric("DESPESA", f"R$ {t_despesa:,.2f}")
c5.metric("SALDO", f"R$ {saldo:,.2f}")

st.divider()

# DETALHAMENTO EM 3 COLUNAS
st.subheader("📝 DETALHAMENTO DE CONTAS")
col_ana, col_rafa, col_casa = st.columns(3)

def desenhar_coluna(titulo, resp, obj_col):
    with obj_col:
        st.markdown(f"### {titulo}")
        df_u = df_m[(df_m["Responsável"] == resp) & (df_m["Tipo"] == "Despesa")].copy()
        if not df_u.empty:
            df_ed = st.data_editor(df_u[["Descrição", "Valor", "Parcela", "Pago"]], key=f"ed_{resp}", hide_index=True, use_container_width=True)
            if st.button(f"CONFIRMAR {titulo}"):
                # Remove os antigos e insere os editados
                df_restante = df[~((df["Mês"] == mes_sel) & (df["Responsável"] == resp) & (df["Tipo"] == "Despesa"))]
                df_final = pd.concat([df_restante, df_ed.assign(Mês=mes_sel, Responsável=resp, Tipo="Despesa", Data=datetime.now().strftime("%d/%m/%Y"))], ignore_index=True)
                salvar_dados(df_final)
                st.rerun()
        else: st.info("Sem contas")

desenhar_coluna("ANA", "Ana", col_ana)
desenhar_coluna("RAFAEL", "Rafael", col_rafa)
desenhar_coluna("CASA", "Casa", col_casa)

st.divider()

# WHATSAPP
st.subheader("📱 RESUMO WHATSAPP")
d_ana = df_m[(df_m["Responsável"] == "Ana") & (df_m["Tipo"] == "Despesa")]["Valor"].sum()
d_rafa = df_m[(df_m["Responsável"] == "Rafael") & (df_m["Tipo"] == "Despesa")]["Valor"].sum()
d_casa = df_m[(df_m["Responsável"] == "Casa") & (df_m["Tipo"] == "Despesa")]["Valor"].sum()

msg = f"*RESUMO DO MÊS: {mes_sel.upper()}*\n"
msg += f"SALÁRIO ANA: R$ {s_ana:,.2f} | SALÁRIO RAFA: R$ {s_rafa:,.2f} | TOTAL ENTRADA: R$ {t_entrada:,.2f}\n"
msg += f"DESPESAS: ANA R$ {d_ana:,.2f} | RAFA R$ {d_rafa:,.2f} | CASA R$ {d_casa:,.2f} | TOTAL R$ {t_despesa:,.2f}\n"
msg += f"*SALDO: R$ {saldo:,.2f}*\n\n"

for _, r in df_m[df_m["Tipo"] == "Despesa"].iterrows():
    msg += f"{'✅' if r['Pago'] else '❌'} {r['Descrição']} | R$ {r['Valor']:,.2f}\n"

st.code(msg, language="markdown")