# Persona Build Helper

Aplicação web multilíngue (**EN / PT-BR**) focada em builds otimizadas de final de jogo para os membros jogáveis de **Persona 3 Reload (P3R)**, **Persona 4 Golden (P4G)** e **Persona 5 Royal (P5R)** de forma clara e concisa, sem depender de outras fontes e exibindo o máximo de dados possíveis para otimização e construção de builds dos companheiros de equipe (não inclui os protagonistas para Skills, obviamente, visto que as possibilidades são infinitas). 

O projeto centraliza afinidades elementais, Personas, Traits/Características, conjuntos recomendados de habilidades (com dados técnicos de fórmula, porcentagem e taxa de crítico) e equipamentos supremos em um banco de dados relacional isolado por jogo.

---

## Funcionalidades Atuais

### Cobertura Completa de Elencos
* **Persona 3 Reload:** Elenco jogável completo com suporte a Características (*Traits*) de atividades do dormitório, afinidades físicas separadas (*Slash / Strike / Pierce*) e nomenclatura oficial localizada em PT-BR.
* **Persona 4 Golden:** Elenco jogável completo contemplando habilidades de Social Link, Passeios de Bicicleta (*Bike Rides*), Terceiro Despertar e equipamentos de chefes opcionais e *The Reaper*. Nomenclatura com termos em EN-US, mas textos em PT-BR.
* **Persona 5 Royal:** Elenco jogável completo utilizando codinomes para evitar spoilers, Traits vinculadas às Personas (incluindo identificação por Persona para personagens com múltiplas Personas, como *Crow*), habilidades do *Jazz Club* / *Confessionário de Kanda*, equipamentos de *Fusion Alarm* e acessórios de *Will Seeds*.

### Interface e Multilinguagem
* **Alternância dinâmica de idioma (EN / PT-BR):** Tradução instantânea no front-end tanto de rótulos estáticos (`data-chave`) quanto de registros vindos do banco (`data-en` / `data-pt`), sem recarregamento de página.
* **Identidade visual por jogo:** Temas dedicados (`theme-p3r`, `theme-p4g`, `theme-p5r`), sprites em SVG padronizados e badges elementais renderizados via macros do Jinja2 (`macros/elements.html`).
* **Dados técnicos nas habilidades:** Descrições enriquecidas com o valor base de dano usado na fórmula do jogo (ex.: `√800`, `√300`), quantidade de acertos, chances de aflições, aumentos percentuais de atributos e taxas de crítico.

### Arquitetura de Dados
* **Isolamento por `game_id`:** Habilidades, equipamentos e Traits são isolados por jogo no SQLite para evitar conflitos entre títulos que compartilham nomes de skills/itens com custos ou efeitos diferentes.
* **Seed modular:** Estrutura separada em módulos por jogo (`seeds/p3r.py`, `seeds/p4g.py`, `seeds/p5r.py`) orquestrados pelo `seed.py`, facilitando manutenção e expansão do catálogo.

---

## Tecnologias Utilizadas

* **Back-end:** Python, Flask, SQLite
* **Front-end:** HTML5 (Jinja2), CSS3, JavaScript
* **Assets:** Sprites, capas e ícones elementais em SVG

---

## Como Executar Localmente

1. **Clone o repositório e acesse a pasta do projeto:**
   ```bash
   git clone <url-do-repositorio>
   cd <pasta-do-projeto>
   ```

2. **Crie e ative um ambiente virtual (recomendado):**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux/macOS:
   source venv/bin/activate
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Popule o banco de dados SQLite:**
   ```bash
   python seed.py
   ```

5. **Inicie a aplicação:**
   ```bash
   python app.py
   ```

---

## Roadmap (Próximas Implementações)

### Estrutura de Navegação e Conteúdo
- [ ] **Páginas individuais por personagem:** Transformar as rotas principais (`/p3r`, `/p4g`, `/p5r`) em telas de seleção (*hub*) com cards dos personagens e mover cada build completa para uma rota própria (ex.: `/p5r/crow`).
- [ ] **Seção de Prós e Contras:** Adicionar um bloco dedicado de pontos fortes e fracos logo abaixo da Trait na página individual de cada personagem.
- [ ] **Notas individuais por Skill:** Permitir observações específicas por habilidade dentro de uma build (ex.: alternativas de slot, sinergias ou variações opcionais), seguindo o mesmo padrão já existente para equipamentos.

### Refatoração do Banco de Dados
- [ ] **Campos técnicos dedicados na tabela de Skills:** Extrair valores atualmente embutidos na descrição — como poder base da fórmula de dano (ex.: `√800`), taxa de crítico e chance de aflição — para colunas próprias na tabela de skills, permitindo exibição padronizada, comparação e filtros futuros.

### Experiência de Uso (UX)
- [ ] **Hover interativo para obtenção de materiais e itens:** Destacar termos-chave dentro dos textos de obtenção de equipamentos (ex.: *Dead Moon's Husk*, *Sooty Scale Armor*, chefes opcionais) com tooltips exibindo onde farmar ou como desbloquear cada material, mantendo compatibilidade com a troca de idioma EN/PT-BR.
- [ ] **Suporte informativo para Navigators (Sendo avaliado):** Avaliar inclusão de páginas informativas para *Fuuka*, *Rise* e *Oracle* exibindo suas habilidades de suporte e desbloqueios.

---

## Referências de Dados

Os dados numéricos, ícones, learnsets e formas de obtenção foram consultados com base em wikis e ferramentas da comunidade. Um dos incentivos para a criação da ferramenta foi, justamente, o fato de informações diferentes estarem espalhadas em diversas fontes (taxa de crítico para apenas algumas skills em um site, em todas no outro, mas no outro não ter quais Personas a obtém, e um terceiro tendo quais as obtém mas sem uma descrição adequada, etc.)
* [Megami Tensei Fusion Tools (`aqiu384`)](https://aqiu384.github.io/megaten-fusion-tool/home)
* [Megami Tensei Wiki](https://megamitensei.fandom.com/) / [Megaten Wiki](https://megatenwiki.com/)
* [Game8](https://game8.co/games/Persona-3-Reload)
* [Gameludens](https://gameludens.com/tool/p3r/en/recipes/)
* [Persona 3 Reload - O próprio jogo foi usado para as traduções em português brasileiro](https://www.sega.com/persona/persona-3-reload)