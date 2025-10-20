import streamlit as st
import pandas as pd

st.title('🏭 Empresas de Manufaturas')

# ---- CARREGAR O ARQUIVO CSV ----
dados = st.file_uploader('Carregar Arquivo da Empresa', type=['csv'])

if dados is not None:
    df = pd.read_csv(dados)
else:
    df = pd.DataFrame(columns=[
        'Data', 'Turno', 'Máquina',
        'Peças Produzidas', 'Peças Defeituosas'
    ])

# ---- MOSTRAR E EDITAR DADOS ----
st.subheader("📋 Dados da Produção (clique para editar)")
df = st.data_editor(df, num_rows="dynamic")  # permite editar e adicionar linhas

# ---- FORMULÁRIO NA LATERAL ----
st.sidebar.header('Adicionar novo registro')
data = st.sidebar.date_input('Data')
turno = st.sidebar.selectbox('Turno', ['Manhã', 'Tarde', 'Noite'])
maquina = st.sidebar.selectbox('Máquina', ['Manual', 'Semiautomática', 'Automática'])
pecas_produzidas = st.sidebar.number_input('Peças Produzidas', min_value=0)
pecas_defeituosas = st.sidebar.number_input('Peças Defeituosas', min_value=0)

if st.sidebar.button('Adicionar'):
    novo = pd.DataFrame({
        'Data': [data],
        'Turno': [turno],
        'Máquina': [maquina],
        'Peças Produzidas': [pecas_produzidas],
        'Peças Defeituosas': [pecas_defeituosas]
    })
    df = pd.concat([df, novo], ignore_index=True)
    st.success('✅ Registro adicionado!')

# ---- SE EXISTEM DADOS ----
if not df.empty:
    df['Data'] = pd.to_datetime(df['Data'])

    # ---- CALCULAR TOTAL E EFICIÊNCIA POR REGISTRO ----
    df['Total'] = df['Peças Produzidas'] - df['Peças Defeituosas']
    df['Eficiência (%)'] = (df['Total'] / df['Peças Produzidas'] * 100).round(1)
    df['Taxa de Defeitos (%)'] = (df['Peças Defeituosas'] / df['Peças Produzidas'] * 100).round(1)

    # ---- ESCOLHA ENTRE CÁLCULOS OU GRÁFICOS ----
    escolha = st.radio(
        "O que você quer ver?",
        ("📈 Cálculos e Alertas", "📊 Gráficos")
    )

    # ---- OPÇÃO: CÁLCULOS E ALERTAS ----
    if escolha == "📈 Cálculos e Alertas":
        st.subheader("📋 Tabela com Cálculos por Registro")
        st.dataframe(df)

        # Alerta geral: eficiência < 90 ou produção < 80
        alerta = df[(df['Eficiência (%)'] < 90) | (df['Peças Produzidas'] < 80)]
        if not alerta.empty:
            st.error('⚠️ Tem registro com eficiência menor que 90% ou produção menor que 80 peças!')
            st.dataframe(alerta[['Data','Turno','Máquina','Peças Produzidas','Peças Defeituosas','Total','Eficiência (%)']])

        # Alerta específico: produção abaixo de 80
        producao_baixa = df[df['Peças Produzidas'] < 80]
        if not producao_baixa.empty:
            st.warning("⚠️ Atenção! A produção caiu abaixo de 80 peças nestes dias:")
            st.dataframe(producao_baixa[['Data','Turno','Máquina','Peças Produzidas']])

        # ---- Eficiência diária ----
        eficiencia_diaria = df.groupby('Data').sum().reset_index()
        eficiencia_diaria['Eficiência Diária (%)'] = (eficiencia_diaria['Total'] / eficiencia_diaria['Peças Produzidas'] * 100).round(1)

        st.subheader('📊 Eficiência diária (%)')
        st.dataframe(eficiencia_diaria[['Data','Peças Produzidas','Total','Eficiência Diária (%)']])

    # ---- OPÇÃO: GRÁFICOS ----
    if escolha == "📊 Gráficos":
        st.subheader('Produção diária por máquina')
        graf1 = df.groupby(['Data', 'Máquina'])['Peças Produzidas'].sum().unstack(fill_value=0)
        st.bar_chart(graf1)

        st.subheader('Eficiência média por máquina')
        graf2 = df.groupby('Máquina')['Eficiência (%)'].mean()
        st.bar_chart(graf2)
        
        st.subheader('Taxa média de defeitos por dia')
        graf3 = df.groupby('Data')['Taxa de Defeitos (%)'].mean()
        st.line_chart(graf3)

    # ---- BOTÃO PARA SALVAR ----
    if st.button('💾 Salvar Dados'):
        df.to_csv('C:/Senai/Empresa.csv', index=False)
        st.success('✅ Dados salvos em C:/Senai/Empresa.csv')