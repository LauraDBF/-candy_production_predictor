import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from src.data_loader import load_real_data, prepare_features_for_model
from src.model_trainer import backtest_model
import warnings
warnings.filterwarnings('ignore')

def render():
    st.header("📈 Previsão de Demanda e Faturamento")
    st.markdown("Projeções baseadas em tendência histórica e validação do modelo.")
    
    df = load_real_data()
    if df.empty:
        st.warning("Sem dados.")
        return

    # --- PARTE 1: BACKTESTING ---
    st.subheader("🎯 Validação do Modelo (Backtesting)")
    st.markdown("O modelo é treinado no passado (80% dos dados) e testado no futuro (20% dos dados).")
    
    with st.container(border=True):
        df_bt = prepare_features_for_model(df)
        
        # 1. Removemos colunas de data para o XGBoost não quebrar
        colunas_para_remover = ['date', 'datetime', 'Data']
        df_bt = df_bt.drop(columns=[c for c in colunas_para_remover if c in df_bt.columns])
            
        # 2. Roda o modelo
        df_resultado_bt, metricas_bt = backtest_model(df_bt, target_col='money', test_size=0.2)
        
        # 3. Inteligência para cruzar as datas corretamente (Backtesting detalhado)
        qtd_resultados = len(df_resultado_bt)
        
        if 'datetime' in df.columns:
            datas_teste = df['datetime'].tail(qtd_resultados).values
            datas_completas = df['datetime']
        else:
            datas_teste = df['date'].tail(qtd_resultados).values
            datas_completas = df['date']
            
        df_bt_plot = pd.DataFrame({
            'Data': datas_teste,
            'Real': df_resultado_bt['Real'].values,
            'Previsto': df_resultado_bt['Previsto'].values
        })
        
        df_bt_plot['Data'] = pd.to_datetime(df_bt_plot['Data'])
        
        # --- NOVO: GRÁFICO DE VISÃO COMPLETA (TREINO x TESTE) ---
        st.markdown("#### Visão Geral do Treinamento e Teste")
        
        # Agrupando o dataset COMPLETO por dia operacional (corte às 22h -> subtrai 4h)
        df_geral = pd.DataFrame({
            'Data': pd.to_datetime(datas_completas),
            'Real': df_bt['money'] if 'money' in df_bt.columns else df['money'] # Fallback caso o target suma
        })
        
        # O target 'money' foi usado para treinar, vamos garantir que ele está no df_geral
        if 'Real' not in df_geral.columns:
            df_geral['Real'] = df['money']
            
        df_geral['Data_Ajustada'] = df_geral['Data'] - pd.Timedelta(hours=4)
        df_geral['Data_Dia'] = df_geral['Data_Ajustada'].dt.date
        df_geral_diario = df_geral.groupby('Data_Dia')['Real'].sum().reset_index()
        df_geral_diario['Data_Dia'] = pd.to_datetime(df_geral_diario['Data_Dia'])
        
        # Identificando a data de corte (80% dos dados)
        index_corte = int(len(df_geral_diario) * 0.8)
        data_corte = df_geral_diario['Data_Dia'].iloc[index_corte]
        
        fig_geral = go.Figure()
        
        # Linha de dados reais completos
        fig_geral.add_trace(go.Scatter(
            x=df_geral_diario['Data_Dia'], y=df_geral_diario['Real'], 
            mode='lines', name='Faturamento Real', 
            line=dict(color='#D3D3D3', width=2) # Cinza para dar destaque à previsão depois
        ))
        
        # Adicionando a linha vertical de corte
        fig_geral.add_vline(
            x=data_corte, line_width=2, line_dash="dash", line_color="#6F4E37",
            annotation_text="Início do Teste (20%)", annotation_position="top right"
        )
        
        # Destacando a parte que foi testada no gráfico geral
        df_teste_diario = df_geral_diario[df_geral_diario['Data_Dia'] >= data_corte]
        fig_geral.add_trace(go.Scatter(
            x=df_teste_diario['Data_Dia'], y=df_teste_diario['Real'], 
            mode='lines', name='Real (Período de Teste)', 
            line=dict(color='#6F4E37', width=2)
        ))
        
        fig_geral.update_layout(
            template="plotly_white", 
            title="Visão Geral: Divisão de Treino (80%) e Teste (20%)",
            hovermode="x unified", 
            yaxis_title="Faturamento (R$)",
            margin=dict(l=20, r=20, t=40, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig_geral, width='stretch')
        
        st.divider()

        # --- GRÁFICO DE BACKTESTING DETALHADO (O que já existia) ---
        st.markdown("#### Detalhamento do Backtesting (Período de Teste)")
        
        df_bt_plot['Data_Ajustada'] = df_bt_plot['Data'] - pd.Timedelta(hours=4)
        df_bt_plot['Data_Dia'] = df_bt_plot['Data_Ajustada'].dt.date
        df_bt_plot_agrupado = df_bt_plot.groupby('Data_Dia')[['Real', 'Previsto']].sum().reset_index()
        
        fig_bt = go.Figure()
        fig_bt.add_trace(go.Scatter(x=df_bt_plot_agrupado['Data_Dia'], y=df_bt_plot_agrupado['Real'], mode='lines', name='Real (Histórico)', line=dict(color='#6F4E37', width=2)))
        fig_bt.add_trace(go.Scatter(x=df_bt_plot_agrupado['Data_Dia'], y=df_bt_plot_agrupado['Previsto'], mode='lines', name='Previsto pelo Modelo', line=dict(color='#D2B48C', width=2, dash='dot')))
        
        fig_bt.update_layout(template="plotly_white", title="Backtesting: O que aconteceu vs O que o modelo previu", hovermode="x unified", yaxis_title="Faturamento (R$)")
        st.plotly_chart(fig_bt, width='stretch')
        
        # Tabela de Dados Brutos com Insight
        with st.expander("Ver dados brutos (Backtesting)"):
            st.info("💡 **Insight:** Diferente do gráfico acima (que agrupa o faturamento total do dia), esta tabela mostra a **previsão transação a transação**. Ou seja, o modelo previu um valor específico para cada compra individual no histórico real.")
            
            df_bt_display = df_bt_plot.copy()
            df_bt_display['Data'] = df_bt_display['Data'].dt.strftime('%d/%m/%Y %H:%M:%S')
            df_bt_display = df_bt_display.sort_values('Data')
            
            df_bt_display = df_bt_display[['Data', 'Real', 'Previsto']].rename(columns={
                'Real': 'Venda Real (R$)', 
                'Previsto': 'Venda Prevista pelo Modelo (R$)'
            })
            
            st.dataframe(
                df_bt_display.style.format({
                    "Venda Real (R$)": "R$ {:.2f}", 
                    "Venda Prevista pelo Modelo (R$)": "R$ {:.2f}"
                }), 
                width='stretch',
                hide_index=True
            )
        
        col_m1, col_m2, col_m3 = st.columns(3)
        col_m1.metric("Erro Médio (MAE)", f"R$ {metricas_bt['mae']}")
        col_m2.metric("Erro Quadrático (RMSE)", f"R$ {metricas_bt['rmse']}")
        col_m3.metric("Poder Explicativo (R²)", f"{metricas_bt['r2']}")

    st.divider()

    # --- PARTE 2: PROJEÇÕES FUTURAS ---
    st.subheader("🔮 Projeções Futuras")
    
    # 1. Agrupamento diário dos dados reais
    df_diario = df.groupby('date')['money'].sum().reset_index().sort_values('date')
    
    # 2. Extração da sazonalidade semanal real
    df_diario['dia_semana'] = df_diario['date'].dt.dayofweek
    media_geral = df_diario['money'].mean()
    sazonalidade = df_diario.groupby('dia_semana')['money'].mean() / media_geral
    
    # 3. Cálculo da tendência recente (média dos últimos 14 dias)
    media_recente = df_diario['money'].tail(14).mean()
    ultima_data = df_diario['date'].max()
    
    # Função auxiliar para gerar os gráficos com sazonalidade aplicada
    def gerar_grafico_projecao(dias, titulo):
        datas_futuras = pd.date_range(start=ultima_data + pd.Timedelta(days=1), periods=dias)
        
        # Aplica a sazonalidade para criar a previsão
        previsao = []
        for data_futura in datas_futuras:
            dia = data_futura.dayofweek
            multiplicador = sazonalidade.get(dia, 1.0) 
            previsao.append(media_recente * multiplicador)
            
        fig = go.Figure()
        df_recente = df_diario.tail(30)
        
        fig.add_trace(go.Scatter(x=df_recente['date'], y=df_recente['money'], name="Histórico Recente", line=dict(color='#6F4E37')))
        fig.add_trace(go.Scatter(x=datas_futuras, y=previsao, name="Previsão", line=dict(color='#A67B5B', dash='dash')))
        
        fig.update_layout(template="plotly_white", title=titulo, yaxis_title="Faturamento (R$)", hovermode="x unified")
        
        # Criando dataframe de previsão para o Raw Data
        df_previsao_raw = pd.DataFrame({'Data': datas_futuras, 'Faturamento_Previsto': previsao})
        
        return fig, sum(previsao), df_previsao_raw

    # --- GRÁFICOS DE CONTEXTO: TENDÊNCIA E SAZONALIDADE ---
    st.markdown("#### Entendendo o Modelo")
    col_ctx1, col_ctx2 = st.columns(2)
    
    with col_ctx1:
        with st.container(border=True):
            st.markdown("**📈 Tendência de Faturamento (Média Móvel 7 dias)**")
            st.caption("Mostra a direção geral do negócio, ignorando as oscilações diárias.")
            
            df_diario['media_movel'] = df_diario['money'].rolling(window=7).mean()
            
            fig_tend = go.Figure()
            fig_tend.add_trace(go.Scatter(x=df_diario['date'], y=df_diario['media_movel'], name="Tendência", line=dict(color='#5C4033', width=3)))
            fig_tend.update_layout(template="plotly_white", margin=dict(l=0, r=0, t=10, b=0), height=250)
            st.plotly_chart(fig_tend, width='stretch')
            
            # NOVO: Raw Data da Tendência
            with st.expander("Ver dados brutos (Tendência)"):
                df_tend_display = df_diario[['date', 'media_movel']].dropna().copy()
                df_tend_display['date'] = pd.to_datetime(df_tend_display['date']).dt.strftime('%Y-%m-%d')
                st.dataframe(df_tend_display, width='stretch')
            
            # INSIGHT DINÂMICO: TENDÊNCIA
            if len(df_diario) >= 60:
                ultimos_30 = df_diario['money'].tail(30).mean()
                anteriores_30 = df_diario['money'].tail(60).head(30).mean()
                variacao = ((ultimos_30 - anteriores_30) / anteriores_30) * 100
                
                if variacao > 0:
                    st.success(f"💡 **Insight:** A tendência é de **crescimento**. O faturamento médio diário dos últimos 30 dias é {variacao:.1f}% maior que no mês anterior.")
                else:
                    st.warning(f"💡 **Insight:** A tendência é de **queda**. O faturamento médio diário dos últimos 30 dias caiu {abs(variacao):.1f}% em relação ao mês anterior.")
            else:
                st.info("💡 **Insight:** Dados insuficientes para calcular a variação de tendência (necessário 60 dias).")

    with col_ctx2:
        with st.container(border=True):
            st.markdown("**📊 Sazonalidade Semanal (Dias da Semana)**")
            st.caption("Mostra como as vendas se comportam em cada dia, evidenciando os picos de finais de semana.")
            
            dias_nomes = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom']
            media_por_dia = df_diario.groupby('dia_semana')['money'].mean().reset_index()
            media_por_dia['Dia'] = media_por_dia['dia_semana'].map(lambda x: dias_nomes[x])
            
            fig_saz = px.bar(
                media_por_dia, x='Dia', y='money', color='money',
                color_continuous_scale=['#D2B48C', '#5C4033'],
                labels={'money': 'Média (R$)'}
            )
            fig_saz.update_layout(template="plotly_white", coloraxis_showscale=False, margin=dict(l=0, r=0, t=10, b=0), height=250)
            st.plotly_chart(fig_saz, width='stretch')
            
            # NOVO: Raw Data da Sazonalidade
            with st.expander("Ver dados brutos (Sazonalidade)"):
                st.dataframe(media_por_dia[['Dia', 'money']].style.format({"money": "R$ {:.2f}"}), width='stretch')
            
            # INSIGHT DINÂMICO: SAZONALIDADE
            idx_max = media_por_dia['money'].idxmax()
            idx_min = media_por_dia['money'].idxmin()
            dia_forte = media_por_dia.loc[idx_max, 'Dia']
            dia_fraco = media_por_dia.loc[idx_min, 'Dia']
            st.success(f"💡 **Insight:** O dia mais forte é **{dia_forte}** e o mais fraco é **{dia_fraco}**. Use isso para planejar a escala da equipe!")

    st.markdown("#### Detalhamento das Previsões")
    col_prev1, col_prev2 = st.columns(2)
    
    with col_prev1:
        with st.container(border=True):
            fig_7, total_7, df_raw_7 = gerar_grafico_projecao(7, "Curto Prazo (7 dias)")
            st.plotly_chart(fig_7, width='stretch')
            
            # NOVO: Raw Data da Previsão 7d
            with st.expander("Ver dados brutos (7d)"):
                df_display_7d = df_raw_7.copy()
                df_display_7d['Data'] = pd.to_datetime(df_display_7d['Data']).dt.strftime('%Y-%m-%d')
                st.dataframe(df_display_7d.style.format({"Faturamento_Previsto": "R$ {:.2f}"}), width='stretch')
                
            st.metric("Faturamento Previsto (7d)", f"R$ {total_7:,.2f}")
            
            # INSIGHT DINÂMICO: 7 DIAS
            media_7d_historica = df_diario['money'].tail(7).sum()
            variacao_7d = ((total_7 - media_7d_historica) / media_7d_historica) * 100
            if variacao_7d > 0:
                st.success(f"💡 **Insight:** A previsão para os próximos 7 dias é **{variacao_7d:.1f}% maior** que o faturamento da última semana.")
            else:
                st.info(f"💡 **Insight:** A previsão para os próximos 7 dias é **{abs(variacao_7d):.1f}% menor** que o faturamento da última semana.")

    with col_prev2:
        with st.container(border=True):
            fig_30, total_30, df_raw_30 = gerar_grafico_projecao(30, "Médio Prazo (30 dias)")
            st.plotly_chart(fig_30, width='stretch')
            
            # NOVO: Raw Data da Previsão 30d
            with st.expander("Ver dados brutos (30d)"):
                df_display_30d = df_raw_30.copy()
                df_display_30d['Data'] = pd.to_datetime(df_display_30d['Data']).dt.strftime('%Y-%m-%d')
                st.dataframe(df_raw_30.style.format({"Faturamento_Previsto": "R$ {:.2f}"}), width='stretch')
                
            st.metric("Faturamento Previsto (30d)", f"R$ {total_30:,.2f}")
            
            # INSIGHT DINÂMICO: 30 DIAS
            media_30d_historica = df_diario['money'].tail(30).sum()
            variacao_30d = ((total_30 - media_30d_historica) / media_30d_historica) * 100
            if variacao_30d > 0:
                st.success(f"💡 **Insight:** Projeção otimista! O próximo mês deve faturar **{variacao_30d:.1f}% a mais** que o mês atual.")
            else:
                st.warning(f"💡 **Insight:** Projeção de cautela. O próximo mês deve faturar **{abs(variacao_30d):.1f}% a menos** que o mês atual.")

    # --- PARTE 3: IMPACTO TRIBUTÁRIO ---
    st.divider()
    st.subheader("💰 Estimativa de Impacto Tributário")
    
    with st.container(border=True):
        aliquota = st.slider("Ajuste a Alíquota Média de Imposto (%)", min_value=1.0, max_value=30.0, value=12.0, step=0.5) / 100
        
        imposto_30 = total_30 * aliquota
        faturamento_liquido = total_30 - imposto_30
        
        col_t1, col_t2, col_t3 = st.columns(3)
        col_t1.metric("Faturamento Bruto (30d)", f"R$ {total_30:,.2f}")
        col_t2.metric(f"Imposto Estimado ({aliquota*100}%)", f"- R$ {imposto_30:,.2f}", delta_color="inverse")
        col_t3.metric("Faturamento Líquido", f"R$ {faturamento_liquido:,.2f}")
        
        # INSIGHT DINÂMICO: IMPOSTO
        st.success(f"💡 **Insight:** Com a alíquota de {aliquota*100}%, você precisará reservar **R$ {imposto_30:,.2f}** do faturamento bruto previsto apenas para impostos. Isso representa {aliquota*100}% do total.")