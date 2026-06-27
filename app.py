import os
from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()

app = Flask(__name__)

# Configuração de CORS
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Configuracao do Banco de Dados
# Uso OBRIGATÓRIO do PostgreSQL via .env
db_url = os.getenv('DATABASE_URL')

if not db_url:
    raise RuntimeError("ERRO CRÍTICO: Variável DATABASE_URL não encontrada no .env. O PostgreSQL é obrigatório.")

app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ============================================
# MODELOS DE BANCO DE DADOS
# ============================================

class Curso(db.Model):
    __tablename__ = 'cursos'
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    instrutor = db.Column(db.String(100), nullable=False)
    progresso = db.Column(db.Integer, default=0)

    def to_dict(self):
        return {
            "id": self.id,
            "titulo": self.titulo,
            "instrutor": self.instrutor,
            "progresso": self.progresso
        }

# ============================================
# CONTEXT PROCESSOR - Usuário padrão (mock)
# ============================================
# Disponibiliza current_user em todos os templates para o XP/Nível do header
# funcionar enquanto o sistema de auth não está plugado.

DEFAULT_USER = {
    "nome": "Aluno Mundu",
    "nome_completo": "Gabriel Lasaro",
    "username": "gabriel",
    "perfil": {
        "nivel": 7,
        "nome_nivel": "Estrategista",
        "xp_total": 1840,
        "xp_proximo_nivel": 2500,
        "xp_percentual": 73,
        "streak": 12,
        "streak_dias": 12,
        "iniciais": "GL",
        "pilar_favorito": "The Feed",
    },
}

@app.context_processor
def inject_user():
    return {"current_user": DEFAULT_USER}

# ============================================
# NOTIFICATIONS — mock global (rede social)
# ============================================
NOTIFICATIONS = [
    {
        "id": "no1",
        "type": "reply",
        "actor_handle": "diego-almeida",
        "verb": "respondeu seu comentário em",
        "target_title": "Como vocês conduzem 1:1 com alguém que não confia em você ainda?",
        "target_url": "/g/gestao-pessoas/post/1-1-com-alguem-que-nao-confia",
        "snippet": "3 meses é a média que eu vejo na coachada. Mas tem um truque: não comece pelo trabalho...",
        "time_ago": "há 12min",
        "is_read": False,
    },
    {
        "id": "no2",
        "type": "follow",
        "actor_handle": "camila-faria",
        "verb": "começou a seguir você",
        "target_title": None,
        "target_url": "/u/camila-faria",
        "snippet": None,
        "time_ago": "há 2h",
        "is_read": False,
    },
    {
        "id": "no3",
        "type": "mention",
        "actor_handle": "mariana-reis",
        "verb": "mencionou você em",
        "target_title": "Stand-up de 9 min funciona pra time de 12?",
        "target_url": "/g/tech-produto/post/standup-9min-time-de-12",
        "snippet": "@gabriel já tinha falado disso no comentário do video da semana passada...",
        "time_ago": "há 5h",
        "is_read": False,
    },
    {
        "id": "no4",
        "type": "upvote",
        "actor_handle": None,
        "verb": "47 pessoas curtiram seu comentário em",
        "target_title": "Como vocês conduzem 1:1...",
        "target_url": "/g/gestao-pessoas/post/1-1-com-alguem-que-nao-confia",
        "snippet": None,
        "time_ago": "ontem",
        "is_read": True,
        "count": 47,
    },
    {
        "id": "no5",
        "type": "community",
        "actor_handle": "bruno-tavares",
        "verb": "publicou em r/carreira-inicial",
        "target_title": "Aplicando o framework WRAP para escolher entre 2 ofertas",
        "target_url": "/g/carreira-inicial/post/wrap-em-2-ofertas-funcionou",
        "snippet": None,
        "time_ago": "ontem",
        "is_read": True,
    },
    {
        "id": "no6",
        "type": "follow",
        "actor_handle": "lucas-pestana",
        "verb": "começou a seguir você",
        "target_title": None,
        "target_url": "/u/lucas-pestana",
        "snippet": None,
        "time_ago": "2 dias atrás",
        "is_read": True,
    },
]

@app.context_processor
def inject_notifications():
    enriched = []
    for n in NOTIFICATIONS:
        enriched.append({
            **n,
            "actor": get_user(n["actor_handle"]) if n.get("actor_handle") else None,
        })
    return {
        "notifications": enriched,
        "unread_count": sum(1 for n in NOTIFICATIONS if not n.get("is_read")),
    }

# ============================================
# DADOS MOCKADOS (serão substituídos pelo banco)
# ============================================

# Dados para a Home - Continue Assistindo
continue_watching = [
    {
        "id": "1",
        "title": "Fundamentos de Growth Marketing",
        "subtitle": "Thiago Nigro • Módulo 3",
        "thumbnail": "https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=600&q=80",
        "duration": "45:30",
        "xp": 50,
        "progress": 65,
        "type": "course",
    },
    {
        "id": "2",
        "title": "Copywriting que Converte",
        "subtitle": "Ana Lima • Aula 7",
        "thumbnail": "https://images.unsplash.com/photo-1455390582262-044cdead277a?w=600&q=80",
        "duration": "32:15",
        "xp": 40,
        "progress": 30,
        "type": "course",
    },
    {
        "id": "3",
        "title": "Estratégias de Precificação",
        "subtitle": "Pedro Mendes • Aula 2",
        "thumbnail": "https://images.unsplash.com/photo-1554224155-8d04cb21cd6c?w=600&q=80",
        "duration": "28:00",
        "xp": 35,
        "progress": 80,
        "type": "masterclass",
    },
]

# Dados - Recomendados
recommended_content = [
    {
        "id": "4",
        "title": "Sales Machine: Vendas Previsíveis",
        "subtitle": "Masterclass com Aaron Ross",
        "thumbnail": "https://images.unsplash.com/photo-1552664730-d307ca884978?w=600&q=80",
        "duration": "2h 15min",
        "xp": 200,
        "type": "masterclass",
        "participants": 1240,
    },
    {
        "id": "5",
        "title": "Liderança na Prática",
        "subtitle": "Curso completo • 8 módulos",
        "thumbnail": "https://images.unsplash.com/photo-1519389950473-47ba0277781c?w=600&q=80",
        "duration": "6h",
        "xp": 450,
        "type": "course",
        "participants": 890,
    },
    {
        "id": "6",
        "title": "Branding Pessoal",
        "subtitle": "Construa sua marca",
        "thumbnail": "https://images.unsplash.com/photo-1493612276216-ee3925520721?w=600&q=80",
        "duration": "3h 30min",
        "xp": 280,
        "type": "course",
        "participants": 2100,
    },
    {
        "id": "7",
        "title": "Negociação Avançada",
        "subtitle": "Técnicas de persuasão",
        "thumbnail": "https://images.unsplash.com/photo-1450101499163-c8848c66ca85?w=600&q=80",
        "duration": "1h 45min",
        "xp": 150,
        "type": "masterclass",
        "participants": 567,
    },
]

# Dados - Collabs
collabs_data = [
    {
        "id": "8",
        "title": "G4 Educação x MUNDU",
        "subtitle": "Gestão de Alta Performance",
        "thumbnail": "https://images.unsplash.com/photo-1542744173-8e7e53415bb0?w=600&q=80",
        "duration": "4h",
        "xp": 600,
        "type": "collab",
        "badge": "Exclusivo",
        "participants": 3200,
    },
    {
        "id": "9",
        "title": "StartSe Partnership",
        "subtitle": "Inovação e Tecnologia",
        "thumbnail": "https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=600&q=80",
        "duration": "3h 20min",
        "xp": 500,
        "type": "collab",
        "badge": "Novo",
        "participants": 1890,
    },
    {
        "id": "10",
        "title": "Endeavor Brasil",
        "subtitle": "Escala e Crescimento",
        "thumbnail": "https://images.unsplash.com/photo-1559136555-9303baea8ebd?w=600&q=80",
        "duration": "5h",
        "xp": 750,
        "type": "collab",
        "badge": "Premium",
        "participants": 4500,
    },
]

# Dados - Cases da Comunidade
cases_data = [
    {
        "id": "11",
        "title": "Como cresci 300% em 6 meses",
        "subtitle": "por Lucas Ferreira • Case aprovado",
        "thumbnail": "https://images.unsplash.com/photo-1507679799987-c73779587ccf?w=600&q=80",
        "xp": 100,
        "type": "case",
        "badge": "Case Oficial",
        "participants": 456,
    },
    {
        "id": "12",
        "title": "Estratégia de Comunidade",
        "subtitle": "por Marina Costa • Case aprovado",
        "thumbnail": "https://images.unsplash.com/photo-1522202176988-66273c2fd55f?w=600&q=80",
        "xp": 100,
        "type": "case",
        "badge": "Case Oficial",
        "participants": 312,
    },
    {
        "id": "13",
        "title": "Automação de Vendas B2B",
        "subtitle": "por Rafael Santos • Case aprovado",
        "thumbnail": "https://images.unsplash.com/photo-1553877522-43269d4ea984?w=600&q=80",
        "xp": 100,
        "type": "case",
        "badge": "Destaque",
        "participants": 678,
    },
]

# Dados - Desafios
challenges_data = [
    {
        "type": "weekly",
        "label": "Semanal",
        "title": "Maratona de Conteúdo",
        "description": "Assista 5 aulas completas esta semana e ganhe XP bônus.",
        "xp": 300,
        "progress": 60,
        "progress_text": "3 de 5 aulas concluídas",
    },
    {
        "type": "daily",
        "label": "Diário",
        "title": "Reflexão do Dia",
        "description": "Escreva uma reflexão sobre o último conteúdo assistido.",
        "xp": 50,
        "progress": 0,
        "progress_text": "Não iniciado",
    },
    {
        "type": "special",
        "label": "Especial",
        "title": "Networking Power",
        "description": "Conecte-se com 3 membros novos da comunidade esta semana.",
        "xp": 200,
        "progress": 33,
        "progress_text": "1 de 3 conexões",
    },
]

# ============================================
# DADOS - 4 PILARES (Segundo Cérebro)
# ============================================

# THE FEED — vídeos curtos (1-3 min) estilo TikTok/Stories
feed_videos = [
    {
        "id": "f1",
        "title": "Como dar feedback que não trava o time",
        "author": "Camila Faria",
        "author_handle": "camila-faria",
        "author_role": "Head de Pessoas • Ex-Nubank",
        "duration": "1:42",
        "category": "Liderança",
        "thumbnail": "https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=800&q=80",
        "framework": "SBI - Situação · Comportamento · Impacto",
        "xp": 15,
        "likes": 1280,
        "comments": 87,
        "saves": 312,
        "views": 23420,
        "live_now": 18,  # pessoas comentando agora
    },
    {
        "id": "f2",
        "title": "A regra dos 3 no first hire",
        "author": "Lucas Pestana",
        "author_handle": "lucas-pestana",
        "author_role": "Founder • Vertical SaaS",
        "duration": "2:15",
        "category": "Empreendedorismo",
        "thumbnail": "https://images.unsplash.com/photo-1521737711867-e3b97375f902?w=800&q=80",
        "framework": "Hire Triad: Habilidade · Atitude · Sintonia",
        "xp": 20,
        "likes": 942,
        "comments": 54,
        "saves": 201,
        "views": 14890,
        "live_now": 7,
    },
    {
        "id": "f3",
        "title": "Pricing: por que descontos quebram seu produto",
        "author": "Marina Costa",
        "author_handle": "marina-costa",
        "author_role": "Estrategista de Pricing",
        "duration": "2:48",
        "category": "Negócios",
        "thumbnail": "https://images.unsplash.com/photo-1554224155-8d04cb21cd6c?w=800&q=80",
        "framework": "Value Ladder Framework",
        "xp": 25,
        "likes": 2103,
        "comments": 142,
        "saves": 489,
        "views": 38120,
        "live_now": 34,
    },
    {
        "id": "f4",
        "title": "O método de Harvard p/ tomar decisão difícil",
        "author": "Pedro Mendes",
        "author_handle": "pedro-mendes",
        "author_role": "Professor Convidado",
        "duration": "1:58",
        "category": "Soft Skills",
        "thumbnail": "https://images.unsplash.com/photo-1454165804606-c3d57bc86b40?w=800&q=80",
        "framework": "WRAP - Widen · Reality-test · Attain · Prepare",
        "xp": 18,
        "likes": 1567,
        "comments": 98,
        "saves": 401,
        "views": 27890,
        "live_now": 22,
    },
    {
        "id": "f5",
        "title": "Stand-up de 9 minutos: o template que uso",
        "author": "Rafael Santos",
        "author_handle": "rafael-santos",
        "author_role": "Tech Lead • Stone",
        "duration": "1:30",
        "category": "Tech",
        "thumbnail": "https://images.unsplash.com/photo-1552664730-d307ca884978?w=800&q=80",
        "framework": "9-Min Standup Template",
        "xp": 12,
        "likes": 678,
        "comments": 41,
        "saves": 156,
        "views": 8920,
        "live_now": 3,
    },
    {
        "id": "f6",
        "title": "Como mapear um conflito antes da conversa",
        "author": "Ana Lima",
        "author_handle": "ana-lima",
        "author_role": "Coach Executiva",
        "duration": "2:30",
        "category": "Liderança",
        "thumbnail": "https://images.unsplash.com/photo-1573496546735-3d62fbb24ba3?w=800&q=80",
        "framework": "Conflict Canvas (Mundu)",
        "xp": 22,
        "likes": 1834,
        "comments": 121,
        "saves": 367,
        "views": 31240,
        "live_now": 12,
    },
]

# Comments do Feed (preview de 2 por vídeo, mock)
FEED_COMMENTS = {
    "f1": [
        {"author_handle": "mariana-reis", "text": "Comecei a aplicar o SBI essa semana — o 'I' é o que mudou tudo. Antes era 'tu tá errado', agora é 'isso atrasou o time em 2 dias'.", "time_ago": "há 4h", "likes": 28},
        {"author_handle": "bruno-tavares", "text": "Como júnior, ajuda demais entender o método pelo lado de quem recebe.", "time_ago": "há 6h", "likes": 14},
    ],
    "f3": [
        {"author_handle": "lucas-pestana", "text": "Marina é a melhor. Apliquei a value ladder e parei de ter aquela conversa de 'tô caro' com cliente.", "time_ago": "há 2h", "likes": 47},
        {"author_handle": "camila-souza", "text": "Compartilhei pra meu sócio. Vamos repensar a tabela toda essa semana.", "time_ago": "há 5h", "likes": 22},
    ],
    "f4": [
        {"author_handle": "diego-almeida", "text": "O W é o mais subutilizado. Maioria das pessoas chega na conversa com 2 opções na mão — listar 4-5 muda o jogo.", "time_ago": "há 3h", "likes": 36},
    ],
    "f6": [
        {"author_handle": "diego-almeida", "text": "Eu coloquei o Conflict Canvas como ritual antes de TODA conversa difícil. Em 6 meses, 0 explosões.", "time_ago": "há 1h", "likes": 52},
    ],
}

# THE LIBRARY — resumos profundos + frameworks editáveis
library_summaries = [
    {
        "id": "l1",
        "title": "Como construir um Segundo Cérebro",
        "author": "Tiago Forte",
        "read_time": "12 min",
        "tag": "Produtividade",
        "excerpt": "O método CODE (Capture · Organize · Destile · Express) aplicado ao aprendizado de liderança.",
        "thumbnail": "https://images.unsplash.com/photo-1455390582262-044cdead277a?w=800&q=80",
        "saves": 2340,
    },
    {
        "id": "l2",
        "title": "Liderança Servidora na prática",
        "author": "Curado por Mundu",
        "read_time": "9 min",
        "tag": "Liderança",
        "excerpt": "Resumo do livro de Robert Greenleaf com os 4 hábitos que líderes de alta performance usam diariamente.",
        "thumbnail": "https://images.unsplash.com/photo-1519389950473-47ba0277781c?w=800&q=80",
        "saves": 1890,
    },
    {
        "id": "l3",
        "title": "O método de Caso de Harvard",
        "author": "Curado por Mundu",
        "read_time": "15 min",
        "tag": "Método",
        "excerpt": "Como usar discussão de caso para acelerar tomada de decisão em times sêniores.",
        "thumbnail": "https://images.unsplash.com/photo-1454165804606-c3d57bc86b40?w=800&q=80",
        "saves": 1456,
    },
    {
        "id": "l4",
        "title": "Negociação: o livro do Chris Voss em 10 min",
        "author": "Curado por Mundu",
        "read_time": "10 min",
        "tag": "Soft Skills",
        "excerpt": "Os 5 princípios de Never Split the Difference adaptados para negociação interna.",
        "thumbnail": "https://images.unsplash.com/photo-1450101499163-c8848c66ca85?w=800&q=80",
        "saves": 2102,
    },
]

library_frameworks = [
    {
        "id": "fw1",
        "slug": "1-1-canvas",
        "title": "1:1 Canvas",
        "description": "Template editável para conduzir 1:1s memoráveis com seu time.",
        "long_description": "Um canvas em 6 quadrantes para tirar o 1:1 do piloto automático. Você preenche antes (3 minutos), o liderado preenche antes (3 minutos), e a conversa acontece em cima dos dois lados — não em cima do calendário.",
        "format": "Notion + PDF",
        "uses": 4320,
        "active_now": 142,
        "version": "v2.3",
        "last_edit_at": "há 2 dias",
        "last_editor_handle": "camila-faria",
        "forks": 87,
        "rating": 4.8,
        "reviews_count": 156,
        "xp": 30,
        "color": "primary",
    },
    {
        "id": "fw2",
        "slug": "feedback-sbi",
        "title": "Feedback SBI",
        "description": "Estrutura Situação · Comportamento · Impacto pronta para preencher.",
        "long_description": "Quando o gatilho fica claro, dar feedback fica simples. O SBI é o método mais usado em Big Tech porque amarra fato a impacto sem julgar a pessoa.",
        "format": "Notion",
        "uses": 3210,
        "active_now": 89,
        "version": "v1.8",
        "last_edit_at": "há 4h",
        "last_editor_handle": "camila-faria",
        "forks": 124,
        "rating": 4.9,
        "reviews_count": 203,
        "xp": 25,
        "color": "secondary",
    },
    {
        "id": "fw3",
        "slug": "okr-trimestral",
        "title": "OKR Trimestral",
        "description": "Planilha + canvas para definir e acompanhar OKRs de time.",
        "long_description": "Inspirado no método do John Doerr (Measure What Matters), adaptado para times de 5-15 pessoas. Inclui calendário de check-in semanal e ritual de fechamento trimestral.",
        "format": "Notion + Sheets",
        "uses": 5680,
        "active_now": 218,
        "version": "v3.1",
        "last_edit_at": "há 1 dia",
        "last_editor_handle": "lucas-pestana",
        "forks": 312,
        "rating": 4.6,
        "reviews_count": 287,
        "xp": 40,
        "color": "accent",
    },
    {
        "id": "fw4",
        "slug": "conflict-canvas",
        "title": "Conflict Canvas",
        "description": "Mapa visual para preparar uma conversa difícil antes que ela aconteça.",
        "long_description": "8 quadrantes pra preencher antes de uma conversa difícil. O quadrante 'O que eu temo perder?' é o que destrava 80% da conversa — preencha primeiro.",
        "format": "PDF editável",
        "uses": 2104,
        "active_now": 67,
        "version": "v2.0",
        "last_edit_at": "há 6h",
        "last_editor_handle": "diego-almeida",
        "forks": 56,
        "rating": 4.9,
        "reviews_count": 142,
        "xp": 35,
        "color": "primary",
    },
    {
        "id": "fw5",
        "slug": "decision-journal",
        "title": "Decision Journal",
        "description": "Diário de decisões para revisitar julgamentos e aprender com erros.",
        "long_description": "Inspirado no diário de decisões do Annie Duke. Você registra a decisão, os critérios, o que esperava — e revisa 3 meses depois. Trata decisão como hipótese, não como certeza.",
        "format": "Notion",
        "uses": 1789,
        "active_now": 34,
        "version": "v1.5",
        "last_edit_at": "há 3 dias",
        "last_editor_handle": "pedro-mendes",
        "forks": 41,
        "rating": 4.7,
        "reviews_count": 89,
        "xp": 20,
        "color": "secondary",
    },
    {
        "id": "fw6",
        "slug": "standup-9-minutos",
        "title": "Stand-up 9 minutos",
        "description": "Template de daily que cabe em 9 min mesmo com time grande.",
        "long_description": "Adaptação do daily ágil para times grandes (10+ pessoas). Cap de 30s por update, bloqueios viram side-call. Funciona porque tira a fila de espera.",
        "format": "PDF",
        "uses": 980,
        "active_now": 22,
        "version": "v1.2",
        "last_edit_at": "há 12h",
        "last_editor_handle": "rafael-santos",
        "forks": 28,
        "rating": 4.5,
        "reviews_count": 47,
        "xp": 15,
        "color": "accent",
    },
]

# Reviews por framework (mock)
FRAMEWORK_REVIEWS = {
    "fw1": [
        {"id": "rv1", "author_handle": "mariana-reis", "rating": 5, "text": "Usei o 1:1 Canvas no meu time herdado e em 3 semanas a temperatura mudou. O quadrante 'energia desta semana' é o diferencial — leva 10 segundos pra responder mas abre conversa real.", "time_ago": "há 4 dias", "helpful": 47},
        {"id": "rv2", "author_handle": "pedro-vianna", "rating": 5, "text": "Forkei e adaptei pra time de 12. Mantive os quadrantes do liderado, mudei a parte do gestor pra ser mais async (preenchimento por escrito). Funcionou.", "time_ago": "há 1 semana", "helpful": 32},
        {"id": "rv3", "author_handle": "bruno-tavares", "rating": 4, "text": "Como liderado, ajudou demais a entender o que esperar do 1:1. Antes eu chegava sem agenda — agora chego com 3 pontos.", "time_ago": "há 2 semanas", "helpful": 21},
    ],
    "fw2": [
        {"id": "rv4", "author_handle": "diego-almeida", "rating": 5, "text": "O SBI sozinho não funciona — funciona com a versão que a Camila adicionou aqui (o 'I' inclui a perspectiva da pessoa). É o que faz a conversa não virar julgamento.", "time_ago": "há 3 dias", "helpful": 64},
        {"id": "rv5", "author_handle": "mariana-reis", "rating": 5, "text": "Tem 6 meses que uso. Já dei 40+ feedbacks com esse template e ZERO virou conflito.", "time_ago": "há 5 dias", "helpful": 58},
    ],
    "fw3": [
        {"id": "rv6", "author_handle": "lucas-pestana", "rating": 4, "text": "OKR é difícil de implementar bem. Esse template ajuda a NÃO definir 12 OKRs (eu definia). O cap de 3 por trimestre é a regra de ouro.", "time_ago": "há 6 dias", "helpful": 89},
        {"id": "rv7", "author_handle": "camila-souza", "rating": 5, "text": "Forkei pra startup early-stage e cortei o ritual semanal. Em time de 6 pessoas semanal é fricção — quinzenal funciona melhor.", "time_ago": "há 1 semana", "helpful": 41},
    ],
    "fw4": [
        {"id": "rv8", "author_handle": "ana-lima", "rating": 5, "text": "Como coach, recomendo pra TODO cliente meu antes de conversa difícil. O quadrante de 'medo' nunca falha em destravar.", "time_ago": "há 2 dias", "helpful": 76},
    ],
    "fw5": [],
    "fw6": [
        {"id": "rv9", "author_handle": "mariana-reis", "rating": 4, "text": "Time de 9 → 11min de stand-up. Antes era 22min. Bem o que a Mundu prometeu.", "time_ago": "há 4 dias", "helpful": 19},
    ],
}

# Frameworks que o usuário atual (Gabriel) forkou
my_brain_forks = [
    {
        "fork_id": "fork1",
        "framework_id": "fw2",
        "framework_title": "Feedback SBI",
        "framework_slug": "feedback-sbi",
        "my_version_label": "SBI + Self-reflection",
        "forked_at": "há 5 dias",
        "uses_my_version": 12,
        "note": "Adicionei um quadrante 'O que eu poderia ter feito diferente?' antes do 'I' — vira espelho da conversa.",
    },
    {
        "fork_id": "fork2",
        "framework_id": "fw4",
        "framework_title": "Conflict Canvas",
        "framework_slug": "conflict-canvas",
        "my_version_label": "Conflict Canvas Async",
        "forked_at": "há 2 semanas",
        "uses_my_version": 8,
        "note": "Versão pra preencher em texto antes de chamada — gestores remotos.",
    },
]

# Pessoas que seguem o "Brain" do Gabriel
brain_followers = [
    {"handle": "bruno-tavares", "since": "Set 2024"},
    {"handle": "mariana-reis", "since": "Dez 2024"},
    {"handle": "diego-almeida", "since": "Jan 2025"},
]

def get_framework(fid):
    return next((f for f in library_frameworks if f["id"] == fid), None)

def get_framework_by_slug(slug):
    return next((f for f in library_frameworks if f["slug"] == slug), None)

# ============================================
# THE GUILD — usuários públicos, comunidades, posts e comentários aninhados
# ============================================

# Usuários (perfis públicos) — chave = handle (URL-safe)
USERS = {
    "gabriel": {
        "handle": "gabriel",
        "nome_completo": "Gabriel Lasaro",
        "iniciais": "GL",
        "role": "Estrategista · V4 Company",
        "bio": "Aprendendo liderança em público. Coleciono frameworks que sobrevivem ao mundo real.",
        "karma": 1420,
        "joined_at": "Jan 2024",
        "followers": 87,
        "following": 142,
        "is_self": True,
    },
    "mariana-reis": {
        "handle": "mariana-reis",
        "nome_completo": "Mariana Reis",
        "iniciais": "MR",
        "role": "Tech Lead · Stone",
        "bio": "Liderando squad de 9 devs há 2 anos. Escrevendo sobre o que dá errado pra que não dê errado pra você.",
        "karma": 3890,
        "joined_at": "Mar 2023",
        "followers": 412,
        "following": 89,
    },
    "bruno-tavares": {
        "handle": "bruno-tavares",
        "nome_completo": "Bruno Tavares",
        "iniciais": "BT",
        "role": "Estagiário em transição · 24 anos",
        "bio": "Primeiro emprego há 8 meses. Cada decisão grande passa por um framework antes.",
        "karma": 678,
        "joined_at": "Set 2024",
        "followers": 56,
        "following": 203,
    },
    "camila-souza": {
        "handle": "camila-souza",
        "nome_completo": "Camila Souza",
        "iniciais": "CS",
        "role": "Founder · SaaS B2B",
        "bio": "Levei 3 anos pra entender pricing. Compartilho aqui os experimentos do mês — ganha quem perde menos cliente.",
        "karma": 5120,
        "joined_at": "Jul 2022",
        "followers": 890,
        "following": 76,
    },
    "diego-almeida": {
        "handle": "diego-almeida",
        "nome_completo": "Diego Almeida",
        "iniciais": "DA",
        "role": "Coach Executivo",
        "bio": "Especialista em conversas difíceis. Antes de cada uma, preencho o Conflict Canvas. Sem exceção.",
        "karma": 2340,
        "joined_at": "Mai 2023",
        "followers": 234,
        "following": 112,
    },
    "pedro-vianna": {
        "handle": "pedro-vianna",
        "nome_completo": "Pedro Vianna",
        "iniciais": "PV",
        "role": "Eng Manager · 12 devs",
        "bio": "Time grande, ritual curto. Procurando jeitos de fazer mais com menos reunião.",
        "karma": 1780,
        "joined_at": "Out 2023",
        "followers": 145,
        "following": 89,
    },
    # === Criadores do Feed (vídeos curtos) ===
    "camila-faria": {
        "handle": "camila-faria",
        "nome_completo": "Camila Faria",
        "iniciais": "CF",
        "role": "Head de Pessoas · Ex-Nubank",
        "bio": "10 anos liderando times de gente. Aqui descomplico o que sai dos livros pro chão de fábrica.",
        "karma": 8920,
        "joined_at": "Jan 2024",
        "followers": 4310,
        "following": 56,
        "is_creator": True,
    },
    "lucas-pestana": {
        "handle": "lucas-pestana",
        "nome_completo": "Lucas Pestana",
        "iniciais": "LP",
        "role": "Founder · Vertical SaaS",
        "bio": "Já contratei errado mais vezes que acertei. Compartilho o que aprendi pra você não pagar o pedágio.",
        "karma": 5640,
        "joined_at": "Fev 2024",
        "followers": 2180,
        "following": 102,
        "is_creator": True,
    },
    "marina-costa": {
        "handle": "marina-costa",
        "nome_completo": "Marina Costa",
        "iniciais": "MC",
        "role": "Estrategista de Pricing",
        "bio": "Cobrar bem é justiça com seu produto. 12 anos ajudando SaaS a parar de dar desconto.",
        "karma": 7340,
        "joined_at": "Jan 2024",
        "followers": 3870,
        "following": 89,
        "is_creator": True,
    },
    "pedro-mendes": {
        "handle": "pedro-mendes",
        "nome_completo": "Pedro Mendes",
        "iniciais": "PM",
        "role": "Professor Convidado · Harvard Online",
        "bio": "Método de caso é meu martelo. Tudo é prego, e tá tudo bem.",
        "karma": 6180,
        "joined_at": "Mar 2024",
        "followers": 2950,
        "following": 23,
        "is_creator": True,
    },
    "rafael-santos": {
        "handle": "rafael-santos",
        "nome_completo": "Rafael Santos",
        "iniciais": "RS",
        "role": "Tech Lead · Stone",
        "bio": "Engenharia humana. Rituals de time que respiram.",
        "karma": 4290,
        "joined_at": "Fev 2024",
        "followers": 1620,
        "following": 78,
        "is_creator": True,
    },
    "ana-lima": {
        "handle": "ana-lima",
        "nome_completo": "Ana Lima",
        "iniciais": "AL",
        "role": "Coach Executiva",
        "bio": "Conversa difícil é minha especialidade. Você prepara comigo, eu te empurro pra lá.",
        "karma": 5120,
        "joined_at": "Jan 2024",
        "followers": 2410,
        "following": 64,
        "is_creator": True,
    },
}

# Comunidades enriquecidas
guild_communities = [
    {
        "id": "c1",
        "slug": "gestao-pessoas",
        "name": "Gestão de Pessoas",
        "members": 3420,
        "posts_today": 28,
        "online_now": 142,
        "icon": "users",
        "color": "primary",
        "description": "Para quem lidera gente — feedbacks, 1:1s, contratação e cultura.",
        "description_long": "A casa de quem lidera pessoas. Aqui debatemos casos reais de feedback, conflito, contratação, ramp-up de novos contratados, cultura de time e tudo o que envolve a parte humana da liderança. Curadoria leve — todo post precisa trazer um caso ou pergunta concreta.",
        "rules": [
            "Casos reais > opiniões abstratas. Se não viveu, não posta.",
            "Anonimize nomes de empresas e pessoas envolvidas.",
            "Resposta com framework cita a fonte (Library, Feed, livro).",
            "Sem auto-promoção fora da quinta-feira de divulgação.",
        ],
        "moderators": ["mariana-reis", "diego-almeida"],
        "created_at": "Jan 2024",
        "related": ["soft-skills", "carreira-inicial"],
    },
    {
        "id": "c2",
        "slug": "tech-produto",
        "name": "Tech & Produto",
        "members": 2780,
        "posts_today": 41,
        "online_now": 218,
        "icon": "cpu",
        "color": "secondary",
        "description": "Engenharia, produto, design e a interseção entre eles.",
        "description_long": "Para quem constrói: devs, PMs, designers e tech leads. Casos de arquitetura, ritual de time, métricas de produto, design system — desde que tragam aprendizado replicável.",
        "rules": [
            "Stack-agnóstico — discuta o problema antes da ferramenta.",
            "Code reviews ficam em PR, não aqui.",
            "Mostre métricas quando for falar de impacto.",
        ],
        "moderators": ["pedro-vianna"],
        "created_at": "Fev 2024",
        "related": ["empreendedorismo", "vendas-growth"],
    },
    {
        "id": "c3",
        "slug": "soft-skills",
        "name": "Soft Skills",
        "members": 4120,
        "posts_today": 19,
        "online_now": 88,
        "icon": "sparkles",
        "color": "accent",
        "description": "Comunicação, negociação, presença executiva e mindset.",
        "description_long": "O músculo invisível que decide promoções. Discutimos negociação, conversas difíceis, comunicação executiva, gestão de energia e tudo que não está no contrato mas pesa todo dia.",
        "rules": [
            "Práticas, não filosofias. Traga o que vai usar amanhã.",
            "Storytelling sim, autoajuda não.",
        ],
        "moderators": ["diego-almeida"],
        "created_at": "Jan 2024",
        "related": ["gestao-pessoas", "carreira-inicial"],
    },
    {
        "id": "c4",
        "slug": "empreendedorismo",
        "name": "Empreendedorismo",
        "members": 1980,
        "posts_today": 33,
        "online_now": 167,
        "icon": "rocket",
        "color": "primary",
        "description": "Founders, sócios e quem tá tirando ideia do papel.",
        "description_long": "Founder solo, co-founder, primeiro CEO contratado. Validação, primeiro hire, primeiro cliente B2B, captação. Foco em decisão real com dado real.",
        "rules": [
            "Pitch de produto vai em /sextou — outros dias é caso.",
            "Compartilhe métrica antes de pedir conselho.",
        ],
        "moderators": ["camila-souza"],
        "created_at": "Jan 2024",
        "related": ["vendas-growth", "tech-produto"],
    },
    {
        "id": "c5",
        "slug": "carreira-inicial",
        "name": "Carreira Inicial",
        "members": 5230,
        "posts_today": 52,
        "online_now": 311,
        "icon": "graduation-cap",
        "color": "secondary",
        "description": "Para o time de 16-30 anos: primeiro emprego, transição e crescimento.",
        "description_long": "A maior comunidade da Mundu. Aqui estão os early-career: estagiários, juniores, recém-formados e quem está mudando de área aos 30. Pergunta crua é bem-vinda — ninguém vai julgar.",
        "rules": [
            "Pergunta 'boba' é a mais respondida. Pergunte.",
            "Salário e oferta sempre podem virar thread.",
            "Nada de printscreen de currículo público.",
        ],
        "moderators": ["bruno-tavares", "mariana-reis"],
        "created_at": "Dez 2023",
        "related": ["soft-skills", "tech-produto"],
    },
    {
        "id": "c6",
        "slug": "vendas-growth",
        "name": "Vendas & Growth",
        "members": 1670,
        "posts_today": 22,
        "online_now": 94,
        "icon": "trending-up",
        "color": "accent",
        "description": "Pipeline, prospecção, copy e tudo que faz a receita crescer.",
        "description_long": "SDRs, AEs, growth marketers, founders que vendem. Casos de outbound, copy que converteu, ICP refinado. Métrica > opinião sempre.",
        "rules": [
            "Sem cold pitch para a comunidade.",
            "Compartilhe número (taxa, ROI) quando for case.",
        ],
        "moderators": ["camila-souza"],
        "created_at": "Fev 2024",
        "related": ["empreendedorismo", "tech-produto"],
    },
]

# Posts (threads) enriquecidos
guild_threads = [
    {
        "id": "t1",
        "slug": "1-1-com-alguem-que-nao-confia",
        "title": "Como vocês conduzem 1:1 com alguém que não confia em você ainda?",
        "author": "mariana-reis",
        "community_slug": "gestao-pessoas",
        "community": "Gestão de Pessoas",
        "time_ago": "há 2h",
        "replies": 34,
        "upvotes": 128,
        "tag": "discussão",
        "post_type": "text",
        "preview": "Acabei de assumir um time herdado e percebi que duas pessoas estão na defensiva. Já vi o vídeo da Camila Faria sobre feedback...",
        "body": (
            "Acabei de assumir um time herdado de 9 devs e percebi que duas pessoas "
            "estão claramente na defensiva — respondem monossílabos no 1:1, evitam "
            "olho no olho, sumiram do Slack interno fora do horário comercial.\n\n"
            "Já vi o vídeo da Camila Faria sobre feedback (SBI), assisti o resumo do "
            "Liderança Servidora aqui na Library, mas tudo isso pressupõe um nível "
            "mínimo de abertura que eu ainda não tenho.\n\n"
            "**Pergunta concreta**: vocês começam o 1:1 falando do trabalho ou da "
            "pessoa? Eu tenho experimentado abrir com 'me conta como tá fora do "
            "trabalho' e na metade das vezes vira silêncio constrangedor.\n\n"
            "Aceito qualquer dica — inclusive 'aguenta firme, leva 3 meses'."
        ),
    },
    {
        "id": "t2",
        "slug": "wrap-em-2-ofertas-funcionou",
        "title": "Aplicando o framework WRAP para escolher entre 2 ofertas de emprego — funcionou",
        "author": "bruno-tavares",
        "community_slug": "carreira-inicial",
        "community": "Carreira Inicial",
        "time_ago": "há 5h",
        "replies": 18,
        "upvotes": 89,
        "tag": "case",
        "post_type": "text",
        "preview": "Compartilhando o caso porque o método salvou minha decisão. Usei as 4 etapas do WRAP em uma planilha simples...",
        "body": (
            "Compartilhando o caso porque o método salvou minha decisão.\n\n"
            "**Contexto**: 24 anos, estagiário virando CLT em uma. Recebi outra oferta "
            "55% maior em outra empresa, fora do setor que eu queria.\n\n"
            "**WRAP que apliquei**:\n"
            "- **W**iden: forcei listar mais que sim/não. Saiu uma 3ª opção (negociar a "
            "atual com o salário da outra) e uma 4ª (recusar as duas e procurar a "
            "empresa-modelo do meu setor). Sem o W eu teria ficado em sim/não.\n"
            "- **R**eality-test: chamei dois conhecidos da empresa nova pra café. "
            "Descobri que o time tinha trocado 3 pessoas em 6 meses. Sinal forte.\n"
            "- **A**ttain distance: dormi sobre a decisão por 4 dias.\n"
            "- **P**repare to be wrong: defini que se em 90 dias a 3ª opção não "
            "rendesse +30%, eu ia ativamente buscar a 4ª.\n\n"
            "**Resultado**: fui na 3ª (negociar) e ganhei +35% sem trocar. Levou 3 "
            "conversas e uma proposta por escrito."
        ),
    },
    {
        "id": "t3",
        "slug": "aumentei-30-pct-e-perdi-5",
        "title": "Pricing: por que aumentei 30% e perdi só 5% dos clientes",
        "author": "camila-souza",
        "community_slug": "empreendedorismo",
        "community": "Empreendedorismo",
        "time_ago": "há 8h",
        "replies": 47,
        "upvotes": 215,
        "tag": "case",
        "post_type": "text",
        "preview": "Inspirada no resumo da Marina Costa, refiz minha tabela de preços usando a Value Ladder. Resultado abaixo...",
        "body": (
            "Inspirada no resumo da Marina Costa (Library), refiz minha tabela de "
            "preços usando a Value Ladder.\n\n"
            "**Antes**: 1 plano de R$199/mês para todo mundo. Margem ok, mas eu sentia "
            "que estava cobrando barato pros clientes grandes e caro pros pequenos.\n\n"
            "**Depois**: 3 planos.\n"
            "- Lite R$149 (recursos cortados — pra atrair entrada)\n"
            "- Pro R$259 (era a posição do antigo R$199, +30%)\n"
            "- Scale R$549 (recursos premium + onboarding 1:1)\n\n"
            "**O que aconteceu em 60 dias**:\n"
            "- 5% dos clientes antigos cancelaram (esperava 15%).\n"
            "- 40% dos antigos migraram pro Pro sem reclamar.\n"
            "- 12% migraram pro Scale (não esperava ninguém).\n"
            "- MRR total subiu 24% mesmo com churn.\n\n"
            "**Aprendizado**: o desconto 'mata margem' que eu evitei foi a coisa mais "
            "óbvia. Mas a real foi a âncora — ter o Scale a R$549 fez o Pro a R$259 "
            "parecer barato pra quem antes pagava R$199."
        ),
    },
    {
        "id": "t4",
        "slug": "conflict-canvas-preenchido",
        "title": "Alguém usa o Conflict Canvas? Compartilho o meu preenchido",
        "author": "diego-almeida",
        "community_slug": "soft-skills",
        "community": "Soft Skills",
        "time_ago": "ontem",
        "replies": 22,
        "upvotes": 76,
        "tag": "framework",
        "post_type": "text",
        "preview": "Tive uma conversa difícil com meu CTO essa semana. Preenchi o canvas antes e o efeito foi notável...",
        "body": (
            "Tive uma conversa difícil com meu CTO essa semana sobre uma decisão "
            "técnica que eu discordava. Preenchi o Conflict Canvas (Library) antes "
            "e o efeito foi notável.\n\n"
            "O quadrante mais útil pra mim foi o '**O que eu temo perder?**' — saiu "
            "que eu temia perder credibilidade técnica, e isso me fez perceber que "
            "eu estava confundindo a discussão técnica com defesa de ego.\n\n"
            "Quando entrei na conversa eu consegui dizer: 'Eu posso estar discordando "
            "por orgulho — me ajuda a separar?' e o tom mudou imediatamente.\n\n"
            "**Recomendação**: preencham antes, não depois."
        ),
    },
    {
        "id": "t5",
        "slug": "standup-9min-time-de-12",
        "title": "Stand-up de 9 min funciona pra time de 12? Estamos testando",
        "author": "pedro-vianna",
        "community_slug": "tech-produto",
        "community": "Tech & Produto",
        "time_ago": "ontem",
        "replies": 31,
        "upvotes": 102,
        "tag": "discussão",
        "post_type": "text",
        "preview": "Adaptamos o template do Rafael Santos. Com 12 pessoas, demos um cap de 30s por update e está dando certo...",
        "body": (
            "Adaptamos o template do Rafael Santos (Feed) pro nosso time de 12.\n\n"
            "**Adaptações**:\n"
            "- Cap de 30s por update (forçado por timer visível na chamada).\n"
            "- 'Bloqueio' não é resolvido na daily — só agendado pra side-call.\n"
            "- Quem não tem nada novo só fala 'segue plano'.\n\n"
            "**3 semanas em**: caímos de 18min pra 11min. O ponto fraco é que perdi a "
            "noção informal de 'tô com problema mas não sei explicar' — antes vinha "
            "no tom de voz.\n\n"
            "Alguém com time de 10+ tem solução pra esse trade-off?"
        ),
    },
]

# Comentários aninhados — chave = post_id; cada item pode ter 'children'
COMMENTS = {
    "t1": [
        {
            "id": "cm1",
            "author": "diego-almeida",
            "body": (
                "3 meses é a média que eu vejo na coachada. Mas tem um truque: "
                "não comece pelo trabalho nem pela vida pessoal — comece pelo "
                "**que eles fizeram bem na semana**. Tira a defensiva sem invadir."
            ),
            "upvotes": 47,
            "time_ago": "há 1h",
            "children": [
                {
                    "id": "cm1a",
                    "author": "mariana-reis",
                    "body": "Vou testar amanhã. Faz sentido — começar reconhecendo desarma sem ser pessoal demais.",
                    "upvotes": 12,
                    "time_ago": "há 45min",
                    "children": [],
                },
                {
                    "id": "cm1b",
                    "author": "pedro-vianna",
                    "body": (
                        "Faço algo parecido — abro com 'me conta uma coisa que tu "
                        "construiu essa semana que ninguém viu'. Funciona pra dev "
                        "porque dev sempre quer mostrar código."
                    ),
                    "upvotes": 9,
                    "time_ago": "há 30min",
                    "children": [],
                },
            ],
        },
        {
            "id": "cm2",
            "author": "camila-souza",
            "body": (
                "Eu tive caso similar e o que mudou foi parar de fazer 1:1 toda "
                "semana. Marquei a cada 2 semanas e o intervalo respirou. As "
                "pessoas começaram a trazer assunto porque tinham acumulado."
            ),
            "upvotes": 28,
            "time_ago": "há 1h",
            "children": [],
        },
        {
            "id": "cm3",
            "author": "bruno-tavares",
            "body": "Falando do outro lado (sou liderado): silêncio às vezes é só timidez. Pergunta direta ajuda mais que pergunta aberta.",
            "upvotes": 19,
            "time_ago": "há 50min",
            "children": [],
        },
    ],
    "t2": [
        {
            "id": "cm4",
            "author": "camila-souza",
            "body": "O W é o que mais escapa porque a gente já chega na conversa com 2 opções na cabeça. Bom uso.",
            "upvotes": 22,
            "time_ago": "há 4h",
            "children": [],
        },
        {
            "id": "cm5",
            "author": "diego-almeida",
            "body": "Ponto extra do P (prepare to be wrong): você definiu o gatilho de revisão. Maioria esquece isso e fica preso na decisão por anos.",
            "upvotes": 18,
            "time_ago": "há 3h",
            "children": [
                {
                    "id": "cm5a",
                    "author": "bruno-tavares",
                    "body": "Sim! O P sozinho me poupou várias broncas no passado em projetos da faculdade.",
                    "upvotes": 6,
                    "time_ago": "há 2h",
                    "children": [],
                },
            ],
        },
    ],
    "t3": [
        {
            "id": "cm6",
            "author": "pedro-vianna",
            "body": "Esse case vai virar referência. A âncora do Scale é ouro — vou aplicar essa semana.",
            "upvotes": 34,
            "time_ago": "há 7h",
            "children": [],
        },
        {
            "id": "cm7",
            "author": "mariana-reis",
            "body": "Curioso: 12% migrando pro Scale sugere que tinha gente subutilizando o produto e querendo mais. Pricing antigo travava.",
            "upvotes": 27,
            "time_ago": "há 6h",
            "children": [
                {
                    "id": "cm7a",
                    "author": "camila-souza",
                    "body": "Exato — descobri 3 clientes que estavam pedindo features 'extras' por e-mail há meses. O Scale apenas formalizou o que eles já queriam pagar.",
                    "upvotes": 14,
                    "time_ago": "há 5h",
                    "children": [],
                },
            ],
        },
    ],
    "t4": [
        {
            "id": "cm8",
            "author": "mariana-reis",
            "body": "O 'temer perder' é o que mais ninguém preenche e é o que destrava tudo. Faço sempre antes de feedback difícil.",
            "upvotes": 14,
            "time_ago": "há 20h",
            "children": [],
        },
    ],
    "t5": [
        {
            "id": "cm9",
            "author": "mariana-reis",
            "body": "Time de 9, mesmo problema. A gente resolveu com 'breakout rooms' — quem precisa fica 5min depois pra side-call.",
            "upvotes": 21,
            "time_ago": "há 18h",
            "children": [],
        },
        {
            "id": "cm10",
            "author": "diego-almeida",
            "body": "O 'tô com problema mas não sei explicar' é sinal social que não cabe em texto/30s. Manter um async-channel separado pra isso pode ajudar.",
            "upvotes": 17,
            "time_ago": "há 16h",
            "children": [],
        },
    ],
}

def get_user(handle):
    """Retorna o usuário pelo handle, ou um objeto 'desconhecido' se não existir."""
    return USERS.get(handle, {
        "handle": handle,
        "nome_completo": handle.replace("-", " ").title(),
        "iniciais": (handle[:2] if handle else "?").upper(),
        "role": "Membro Mundu",
        "bio": "",
        "karma": 0,
        "joined_at": "—",
        "followers": 0,
        "following": 0,
    })

def get_community(slug):
    return next((c for c in guild_communities if c["slug"] == slug), None)

def get_post(post_id):
    return next((t for t in guild_threads if t["id"] == post_id), None)

def get_post_by_slug(community_slug, post_slug):
    return next(
        (t for t in guild_threads
         if t["community_slug"] == community_slug and t["slug"] == post_slug),
        None
    )

def count_comments(comments):
    """Conta comentários recursivamente (pai + filhos aninhados)."""
    total = 0
    for c in comments or []:
        total += 1 + count_comments(c.get("children", []))
    return total

# ============================================
# HOME SOCIAL — feed unificado (Fase 3)
# ============================================

# Notas públicas (Quick Notes que outros usuários decidiram compartilhar)
public_notes = [
    {
        "id": "pn1",
        "author_handle": "mariana-reis",
        "title": "SBI funciona melhor logo após o gatilho",
        "body": "Tentei deixar pra dar feedback no 1:1 da semana seguinte e perdi a janela. Próxima vez: dou em até 24h ou esqueço. Atrasar é parte do impacto.",
        "source_label": "Vídeo: Como dar feedback que não trava o time",
        "source_handle": "camila-faria",
        "tags": ["liderança", "feedback"],
        "likes": 156,
        "comments": 12,
        "saves": 87,
        "time_ago": "há 4h",
        "_sort": 240,  # minutos atrás (pra ordenação)
    },
    {
        "id": "pn2",
        "author_handle": "bruno-tavares",
        "title": "WRAP me poupou 6 meses de arrependimento",
        "body": "Listei 4 opções em vez de 2. A 3ª (que eu nem tinha cogitado) acabou sendo a vencedora. Recomendo demais — tem que forçar o W.",
        "source_label": "Vídeo: O método de Harvard p/ tomar decisão difícil",
        "source_handle": "pedro-mendes",
        "tags": ["soft skills", "decisão"],
        "likes": 234,
        "comments": 28,
        "saves": 112,
        "time_ago": "há 7h",
        "_sort": 420,
    },
    {
        "id": "pn3",
        "author_handle": "diego-almeida",
        "title": "Conflict Canvas: o quadrante 'temer perder' destrava tudo",
        "body": "Em 5 conversas difíceis essa semana, esse quadrante sozinho fez 80% do trabalho. Se eu pudesse usar só 1 framework, seria esse.",
        "source_label": "Framework: Conflict Canvas",
        "source_handle": None,
        "tags": ["soft skills", "conflito"],
        "likes": 312,
        "comments": 47,
        "saves": 178,
        "time_ago": "ontem",
        "_sort": 1500,
    },
]

# Quem o usuário (Gabriel) segue — usado pra filtro "Seguindo"
followed_handles = [
    "camila-faria", "mariana-reis", "diego-almeida",
    "marina-costa", "pedro-mendes", "camila-souza",
]

# Trending topics da Mundu (sidebar widget)
trending_topics = [
    {"label": "Pricing", "posts": 47, "trend": "+12"},
    {"label": "1:1", "posts": 32, "trend": "+8"},
    {"label": "Conflict Canvas", "posts": 28, "trend": "+5"},
    {"label": "WRAP", "posts": 24, "trend": "+19"},
    {"label": "Stand-up", "posts": 19, "trend": "+3"},
]

# Sugestões de quem seguir (sidebar widget — exclui já seguidos)
def get_who_to_follow(limit=3):
    candidates = [u for h, u in USERS.items()
                  if h not in followed_handles
                  and not u.get("is_self")
                  and h != DEFAULT_USER.get("username")]
    candidates.sort(key=lambda u: u.get("karma", 0), reverse=True)
    return candidates[:limit]

def build_unified_feed(sort="for-you"):
    """
    Mistura vídeos do Feed, threads da Guild, frameworks da Library e
    notas públicas em uma timeline unificada estilo rede social.

    sort: 'for-you' (cronológico), 'following' (só de quem segue),
          'popular' (engagement), 'community' (só threads da Guild)
    """
    items = []

    # Vídeos do Feed (são "posts" do criador)
    feed_minutes = [180, 300, 60, 720, 1440, 240]  # mock de "há X minutos"
    for i, v in enumerate(feed_videos):
        author = get_user(v["author_handle"])
        items.append({
            "kind": "video",
            "id": v["id"],
            "actor": author,
            "actor_handle": v["author_handle"],
            "verb": "publicou um vídeo no Feed",
            "time_ago": v.get("time_ago") or _ago(feed_minutes[i % len(feed_minutes)]),
            "_sort": feed_minutes[i % len(feed_minutes)],
            "engagement": {
                "likes": v["likes"],
                "comments": v["comments"],
                "saves": v["saves"],
            },
            "payload": v,
        })

    # Threads da Guild
    thread_minutes = [120, 300, 480, 1440, 1500]
    for i, t in enumerate(guild_threads):
        author = get_user(t["author"])
        items.append({
            "kind": "thread",
            "id": t["id"],
            "actor": author,
            "actor_handle": t["author"],
            "verb": "postou em r/" + t["community_slug"],
            "time_ago": t["time_ago"],
            "_sort": thread_minutes[i % len(thread_minutes)],
            "engagement": {
                "upvotes": t["upvotes"],
                "comments": t["replies"],
            },
            "payload": t,
        })

    # Notas públicas
    for pn in public_notes:
        items.append({
            "kind": "public_note",
            "id": pn["id"],
            "actor": get_user(pn["author_handle"]),
            "actor_handle": pn["author_handle"],
            "verb": "compartilhou uma nota",
            "time_ago": pn["time_ago"],
            "_sort": pn["_sort"],
            "engagement": {
                "likes": pn["likes"],
                "comments": pn["comments"],
                "saves": pn["saves"],
            },
            "payload": pn,
        })

    # Frameworks "publicados" (mock — entendemos como Mundu lançou novo template)
    fw_minutes = [600, 1200]
    for i, fw in enumerate(library_frameworks[:2]):
        items.append({
            "kind": "framework",
            "id": fw["id"],
            "actor": {
                "handle": "mundu",
                "nome_completo": "Mundu Academy",
                "iniciais": "M",
                "role": "Curadoria oficial",
            },
            "actor_handle": "mundu",
            "verb": "lançou um novo framework",
            "time_ago": _ago(fw_minutes[i % len(fw_minutes)]),
            "_sort": fw_minutes[i % len(fw_minutes)],
            "engagement": {"saves": fw["uses"]},
            "payload": fw,
        })

    # Aplicar filtros por sort
    if sort == "following":
        items = [it for it in items if it["actor_handle"] in followed_handles]
    elif sort == "community":
        items = [it for it in items if it["kind"] == "thread"]
    elif sort == "popular":
        # Score de engajamento simples
        def score(it):
            e = it["engagement"]
            return (e.get("likes", 0) + e.get("upvotes", 0)
                    + e.get("comments", 0) * 3 + e.get("saves", 0) * 2)
        items.sort(key=score, reverse=True)
        return items
    # for-you (default): ordena cronológico
    items.sort(key=lambda it: it["_sort"])
    return items

def _ago(minutes):
    """Helper: 90 -> 'há 1h 30min'."""
    if minutes < 60: return f"há {minutes}min"
    if minutes < 1440: return f"há {minutes // 60}h"
    days = minutes // 1440
    return "ontem" if days == 1 else f"há {days} dias"

# MY BRAIN — notas pessoais, frameworks salvos e progresso gamificado
my_brain_notes = [
    {
        "id": "n1",
        "title": "SBI funciona quando o gatilho é claro",
        "source": "Vídeo: Como dar feedback que não trava o time",
        "source_type": "feed",
        "date": "Hoje, 14:32",
        "content": "Quando o comportamento foi público, dar SBI em público também aumenta credibilidade — não atrasar é parte do impacto.",
        "tags": ["liderança", "feedback"],
        "is_public": False,
    },
    {
        "id": "n2",
        "title": "Decisão difícil = listar opções fora do binário",
        "source": "Resumo: O método de Harvard p/ decisão difícil",
        "source_type": "feed",
        "date": "Ontem, 19:08",
        "content": "Sempre que cair em sim/não, perguntar: e se eu pudesse fazer os dois? E se nenhum dos dois? O W de WRAP é o mais subutilizado.",
        "tags": ["soft skills", "decisão"],
        "is_public": True,
        "likes": 23,
        "comments_count": 4,
    },
    {
        "id": "n3",
        "title": "Pricing — desconto é veneno doce",
        "source": "Vídeo: Pricing por que descontos quebram seu produto",
        "source_type": "feed",
        "date": "2 dias atrás",
        "content": "Se eu der 20% off, preciso vender 25% a mais só pra empatar margem. Não vale a pena — testar value ladder antes.",
        "tags": ["negócios", "pricing"],
        "is_public": True,
        "likes": 47,
        "comments_count": 8,
    },
    {
        "id": "n4",
        "title": "Conflict Canvas: começar sempre pelo medo",
        "source": "Framework: Conflict Canvas",
        "source_type": "framework",
        "date": "Semana passada",
        "content": "O quadrante 'O que eu temo perder?' destrava 80% da conversa. Antes de listar fatos, listar medos.",
        "tags": ["soft skills", "conflito"],
        "is_public": False,
    },
]

my_brain_saved = [
    {"id": "fw1", "title": "1:1 Canvas", "type": "framework"},
    {"id": "fw2", "title": "Feedback SBI", "type": "framework"},
    {"id": "fw4", "title": "Conflict Canvas", "type": "framework"},
    {"id": "l1", "title": "Como construir um Segundo Cérebro", "type": "summary"},
    {"id": "l4", "title": "Negociação: Chris Voss em 10 min", "type": "summary"},
]

my_brain_streak = [
    {"day": "S", "active": True},
    {"day": "T", "active": True},
    {"day": "Q", "active": True},
    {"day": "Q", "active": True},
    {"day": "S", "active": True},
    {"day": "S", "active": True},
    {"day": "D", "active": False},  # hoje
]

# ============================================
# ROTAS DE PÁGINAS (Templates)
# ============================================

@app.route('/')
def index():
    sort = request.args.get('sort', 'for-you')
    if sort not in ('for-you', 'following', 'popular', 'community'):
        sort = 'for-you'
    feed = build_unified_feed(sort=sort)
    return render_template('index.html',
        feed=feed,
        sort=sort,
        trending_topics=trending_topics,
        who_to_follow=get_who_to_follow(3),
        followed_count=len(followed_handles),
    )

@app.route('/explorar')
def explorar():
    """Catálogo curado — conteúdo editorial que não cabe no feed social."""
    return render_template('explorar.html',
        continue_watching=continue_watching,
        recommended=recommended_content,
        collabs=collabs_data,
        cases=cases_data,
        challenges=challenges_data,
        feed_top=feed_videos[:6],
        library_frameworks_top=library_frameworks[:6],
        library_reads=library_summaries[:4],
        guild_hot=guild_threads[:3],
    )

# ---------- 4 PILARES ----------

@app.route('/feed')
def feed():
    # Enriquece cada vídeo com até 2 comentários preview
    enriched = []
    for v in feed_videos:
        comments_preview = FEED_COMMENTS.get(v["id"], [])
        enriched.append({
            **v,
            "comments_preview": [
                {**c, "author_user": get_user(c["author_handle"])}
                for c in comments_preview
            ],
        })
    return render_template('feed.html', videos=enriched)

@app.route('/library')
def library():
    return render_template('library.html',
        summaries=library_summaries,
        frameworks=library_frameworks
    )

@app.route('/library/framework/<slug>')
def framework_detail(slug):
    framework = get_framework_by_slug(slug)
    if not framework:
        return render_template('404.html', resource=f"Framework {slug}"), 404
    editor = get_user(framework["last_editor_handle"])
    raw_reviews = FRAMEWORK_REVIEWS.get(framework["id"], [])
    reviews = [{**r, "author_user": get_user(r["author_handle"])} for r in raw_reviews]
    # Frameworks relacionados (mock — outros de mesma cor)
    related = [f for f in library_frameworks
               if f["color"] == framework["color"] and f["id"] != framework["id"]][:3]
    return render_template('framework.html',
        framework=framework,
        editor=editor,
        reviews=reviews,
        related=related,
    )

@app.route('/guild')
def guild():
    # Enriquecer threads com objeto autor para os links de perfil funcionarem
    enriched_threads = [
        {**t, "author_user": get_user(t["author"])} for t in guild_threads
    ]
    return render_template('guild.html',
        communities=guild_communities,
        threads=enriched_threads
    )

# --- Reddit-like: comunidade, thread e perfil público ---

@app.route('/g/<slug>')
def community_page(slug):
    community = get_community(slug)
    if not community:
        return render_template('404.html', resource=f"Comunidade /g/{slug}"), 404

    # Posts dessa comunidade ordenados por upvotes desc (Hot mock)
    sort = request.args.get('sort', 'hot')
    posts = [t for t in guild_threads if t["community_slug"] == slug]
    if sort == 'top':
        posts.sort(key=lambda p: p["upvotes"], reverse=True)
    elif sort == 'new':
        # Mock: ordem inversa de inserção (último primeiro)
        posts = list(reversed(posts))
    else:  # hot / rising — mock: upvotes
        posts.sort(key=lambda p: p["upvotes"], reverse=True)

    # Adicionar autor enriquecido em cada post
    posts = [{**p, "author_user": get_user(p["author"])} for p in posts]

    # Buscar comunidades relacionadas em objeto completo
    related = [get_community(s) for s in community.get("related", []) if get_community(s)]

    # Moderadores como usuários
    mods = [get_user(h) for h in community.get("moderators", [])]

    return render_template('community.html',
        community=community,
        posts=posts,
        sort=sort,
        related=related,
        moderators=mods,
    )

@app.route('/g/<community_slug>/post/<post_slug>')
def thread_page(community_slug, post_slug):
    community = get_community(community_slug)
    post = get_post_by_slug(community_slug, post_slug)
    if not community or not post:
        return render_template('404.html', resource=f"/g/{community_slug}/post/{post_slug}"), 404

    author = get_user(post["author"])
    raw_comments = COMMENTS.get(post["id"], [])
    total_comments = count_comments(raw_comments)

    # Enriquecer recursivamente os comentários com objeto de autor
    def enrich(comments):
        out = []
        for c in comments:
            out.append({
                **c,
                "author_user": get_user(c["author"]),
                "children": enrich(c.get("children", [])),
            })
        return out

    comments = enrich(raw_comments)
    related = [get_community(s) for s in community.get("related", []) if get_community(s)]
    mods = [get_user(h) for h in community.get("moderators", [])]

    return render_template('thread.html',
        community=community,
        post=post,
        author=author,
        comments=comments,
        total_comments=total_comments,
        related=related,
        moderators=mods,
    )

@app.route('/u/<handle>')
def user_profile(handle):
    # Só serve perfil de usuário registrado de verdade — get_user() faz stub
    # para qualquer handle (necessário para autoria de threads/comments), mas
    # a página de perfil precisa do registro real.
    if handle not in USERS:
        return render_template('404.html', resource=f"@{handle}"), 404
    user = USERS[handle]

    # Posts deste usuário em qualquer comunidade
    user_posts = [
        {**t, "author_user": user, "community_obj": get_community(t["community_slug"])}
        for t in guild_threads if t["author"] == handle
    ]

    # Comentários do usuário (achatados em uma lista cronológica simples)
    user_comments = []
    for post_id, comment_tree in COMMENTS.items():
        post_obj = get_post(post_id)
        def walk(comments):
            for c in comments:
                if c["author"] == handle:
                    user_comments.append({**c, "post": post_obj})
                walk(c.get("children", []))
        walk(comment_tree)

    tab = request.args.get('tab', 'posts')

    return render_template('profile.html',
        user=user,
        posts=user_posts,
        comments=user_comments,
        tab=tab,
        is_self=user.get("is_self", False),
    )

# ---------- API DE ENGAJAMENTO (mock — não persiste) ----------

@app.route('/api/post/<post_id>/vote', methods=['POST'])
def vote_post(post_id):
    payload = request.get_json(silent=True) or {}
    direction = payload.get('direction')  # 'up', 'down' ou None (toggle off)
    if direction not in ('up', 'down', None):
        return jsonify({"erro": "direction deve ser 'up', 'down' ou null"}), 400
    post = get_post(post_id)
    if not post:
        return jsonify({"erro": "post não encontrado"}), 404
    return jsonify({"ok": True, "post_id": post_id, "direction": direction})

@app.route('/api/comment/<comment_id>/vote', methods=['POST'])
def vote_comment(comment_id):
    payload = request.get_json(silent=True) or {}
    direction = payload.get('direction')
    if direction not in ('up', 'down', None):
        return jsonify({"erro": "direction deve ser 'up', 'down' ou null"}), 400
    return jsonify({"ok": True, "comment_id": comment_id, "direction": direction})

@app.route('/api/post', methods=['POST'])
def create_post():
    payload = request.get_json(silent=True) or {}
    required = ['community_slug', 'title', 'post_type']
    missing = [k for k in required if not payload.get(k)]
    if missing:
        return jsonify({"erro": f"campos faltando: {', '.join(missing)}"}), 400
    if not get_community(payload['community_slug']):
        return jsonify({"erro": "comunidade inválida"}), 404
    return jsonify({
        "ok": True,
        "post": {
            "community_slug": payload['community_slug'],
            "title": payload['title'],
            "post_type": payload['post_type'],
            "body": payload.get('body', ''),
            "url": payload.get('url', ''),
        }
    }), 201

@app.route('/api/comment', methods=['POST'])
def create_comment():
    payload = request.get_json(silent=True) or {}
    required = ['post_id', 'body']
    missing = [k for k in required if not payload.get(k)]
    if missing:
        return jsonify({"erro": f"campos faltando: {', '.join(missing)}"}), 400
    if not get_post(payload['post_id']):
        return jsonify({"erro": "post não encontrado"}), 404
    return jsonify({
        "ok": True,
        "comment": {
            "post_id": payload['post_id'],
            "body": payload['body'],
            "parent_id": payload.get('parent_id'),
        }
    }), 201

@app.route('/api/community/<slug>/join', methods=['POST'])
def join_community(slug):
    if not get_community(slug):
        return jsonify({"erro": "comunidade não encontrada"}), 404
    payload = request.get_json(silent=True) or {}
    joined = bool(payload.get('joined', True))
    return jsonify({"ok": True, "slug": slug, "joined": joined})

@app.route('/api/follow/<handle>', methods=['POST'])
def follow_user(handle):
    if handle not in USERS:
        return jsonify({"erro": "usuário não encontrado"}), 404
    payload = request.get_json(silent=True) or {}
    following = bool(payload.get('following', True))
    return jsonify({"ok": True, "handle": handle, "following": following})

# === Library: fork, review, share ===

@app.route('/api/framework/<framework_id>/fork', methods=['POST'])
def fork_framework(framework_id):
    fw = get_framework(framework_id)
    if not fw:
        return jsonify({"erro": "framework não encontrado"}), 404
    payload = request.get_json(silent=True) or {}
    fork_name = payload.get('name', f"{fw['title']} (meu fork)")
    return jsonify({
        "ok": True,
        "fork": {
            "framework_id": framework_id,
            "name": fork_name,
            "owner": DEFAULT_USER.get("username"),
        }
    }), 201

@app.route('/api/framework/<framework_id>/review', methods=['POST'])
def review_framework(framework_id):
    fw = get_framework(framework_id)
    if not fw:
        return jsonify({"erro": "framework não encontrado"}), 404
    payload = request.get_json(silent=True) or {}
    rating = payload.get('rating')
    text = (payload.get('text') or '').strip()
    if not isinstance(rating, int) or rating < 1 or rating > 5:
        return jsonify({"erro": "rating deve ser inteiro entre 1 e 5"}), 400
    if not text:
        return jsonify({"erro": "review precisa de texto"}), 400
    return jsonify({
        "ok": True,
        "review": {"framework_id": framework_id, "rating": rating, "text": text}
    }), 201

# === Feed: share to Guild ===

@app.route('/api/share-to-guild', methods=['POST'])
def share_to_guild():
    payload = request.get_json(silent=True) or {}
    source_type = payload.get('source_type')  # 'video' | 'framework' | 'note'
    source_id = payload.get('source_id')
    community_slug = payload.get('community_slug', 'gestao-pessoas')
    if not source_type or not source_id:
        return jsonify({"erro": "source_type e source_id são obrigatórios"}), 400
    if not get_community(community_slug):
        return jsonify({"erro": "comunidade inválida"}), 404
    return jsonify({
        "ok": True,
        "shared": {
            "source_type": source_type,
            "source_id": source_id,
            "community_slug": community_slug,
        }
    }), 201

# === My Brain: toggle public ===

@app.route('/api/note/<note_id>/toggle-public', methods=['POST'])
def toggle_note_public(note_id):
    note = next((n for n in my_brain_notes if n["id"] == note_id), None)
    if not note:
        return jsonify({"erro": "nota não encontrada"}), 404
    payload = request.get_json(silent=True) or {}
    is_public = bool(payload.get('is_public', not note.get("is_public")))
    note["is_public"] = is_public
    return jsonify({"ok": True, "note_id": note_id, "is_public": is_public})

# === Notifications ===

@app.route('/api/notifications', methods=['GET'])
def list_notifications():
    return jsonify({
        "notifications": NOTIFICATIONS,
        "unread_count": sum(1 for n in NOTIFICATIONS if not n.get("is_read")),
    })

@app.route('/api/notifications/<notif_id>/read', methods=['POST'])
def read_notification(notif_id):
    notif = next((n for n in NOTIFICATIONS if n["id"] == notif_id), None)
    if not notif:
        return jsonify({"erro": "notificação não encontrada"}), 404
    notif["is_read"] = True
    return jsonify({"ok": True, "id": notif_id})

@app.route('/api/notifications/read-all', methods=['POST'])
def read_all_notifications():
    for n in NOTIFICATIONS:
        n["is_read"] = True
    return jsonify({"ok": True, "marked": len(NOTIFICATIONS)})

@app.route('/my-brain')
def my_brain():
    tab = request.args.get('tab', 'private')
    if tab not in ('private', 'public', 'saved', 'forks', 'followers'):
        tab = 'private'

    # Stats expandidas
    public_notes_count = sum(1 for n in my_brain_notes if n.get("is_public"))
    brain_karma = sum(n.get("likes", 0) for n in my_brain_notes if n.get("is_public"))

    # Enriquecer brain_followers
    followers = [{**get_user(f["handle"]), "since": f["since"]} for f in brain_followers]

    return render_template('my_brain.html',
        notes=my_brain_notes,
        saved_items=my_brain_saved,
        streak=my_brain_streak,
        forks=my_brain_forks,
        followers=followers,
        tab=tab,
        public_notes_count=public_notes_count,
        brain_karma=brain_karma,
    )

# ---------- ROTAS LEGADAS (mantidas para reuso) ----------

@app.route('/perfil')
def perfil():
    return render_template('perfil.html')

@app.route('/config')
def config():
    return render_template('config.html')

@app.route('/trilhas')
def trilhas():
    return render_template('trilhas.html')

@app.route('/conteudos')
def conteudos():
    return render_template('conteudos.html')

@app.route('/desafios')
def desafios():
    return render_template('desafios.html')

@app.route('/ao-vivo')
def ao_vivo():
    return render_template('ao_vivo.html')

@app.route('/insumos')
def insumos():
    return render_template('insumos.html')

@app.route('/networking')
def networking():
    return render_template('networking.html')

# ============================================
# ROTAS DE API (JSON)
# ============================================

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({
        "status": "Online",
        "mensagem": "Backend Flask e PostgreSQL configurados!"
    })

@app.route('/api/cursos', methods=['GET'])
def get_cursos():
    try:
        cursos = Curso.query.all()
        return jsonify([curso.to_dict() for curso in cursos])
    except Exception as e:
        return jsonify({"erro": str(e)}), 500

# Quick Note (Segundo Cérebro) — mock endpoint que aceita o POST do front
@app.route('/api/quick-note', methods=['POST'])
def quick_note():
    payload = request.get_json(silent=True) or {}
    note = {
        "title": payload.get("title", "Nota rápida"),
        "content": payload.get("content", ""),
        "source": payload.get("source", ""),
    }
    return jsonify({"ok": True, "note": note}), 201

# ============================================
# INICIALIZAÇÃO
# ============================================

if __name__ == '__main__':
    # Cria as tabelas obrigatoriamente no PostgreSQL
    with app.app_context():
        try:
            db.create_all()
            print("[OK] Conectado ao PostgreSQL e tabelas verificadas.")
        except Exception as e:
            print(f"[ERRO CRÍTICO] Falha ao conectar ao PostgreSQL: {e}")
            exit(1) # Interrompe a execução se o banco for obrigatório

    app.run(debug=True, port=5001)
