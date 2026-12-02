Checklist
1. src/database.py
[ ] Verificar se as funções create_tables, to_sql e read_from_sql estão corretamente definidas.
[ ] Garantir que as tabelas estejam sendo criadas corretamente no banco de dados SQLite.
[ ] Testar a inserção e leitura de dados do DataFrame para o Banco de Dados SQLite.
2. src/mock_ingestion.py
[ ] Verificar se a função simulate_new_day está gerando registros fictícios corretamente baseados na média histórica.
[ ] Testar a inserção dos novos registros no banco de dados SQLite.
3. src/pipeline.py
[ ] Verificar se o fluxo da pipeline está sendo executado corretamente (simulação, treinamento e salvamento do modelo).
[ ] Garantir que os comandos necessários estejam sendo chamados corretamente no script.
4. app/main.py
[ ] Verificar se a interface web Streamlit está funcionando conforme especificado.
[ ] Garantir que a logo da cafeteria "Aufredo" seja exibida corretamente na interface web.
[ ] Testar as abas e funções interativas (simulação de novos dias, previsões, etc.).
5. README.md
[ ] Verificar se todas as informações necessárias sobre a cafeteria "Aufredo" estão inclusas no README.
[ ] Garantir que o arquivo README esteja formatado corretamente e seja fácil de ler.
6. requirements.txt
[ ] Verificar se todas as dependências necessárias estão listadas corretamente com as versões exatas.
[ ] Testar a instalação das dependências usando o script build_local.sh.
Tarefas Adicionais
Testes Unitários: Implementar testes unitários para as funções em src/database.py, src/mock_ingestion.py e src/pipeline.py.
Documentação: Adicionar mais comentários no código para melhorar a documentação.
Erros de Exceção: Adicionar tratamento de erros para lidar com possíveis exceções que podem ocorrer durante o processo.