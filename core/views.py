from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from cursos.models import Modulo, Trilha, TrilhaModulo, Desafio, ProgressoModulo, ProgressoDesafio

# ============================================
# DADOS MOCKADOS (home — dependem do usuário logado)
# ============================================

_continue_watching = [
    {"id": "1", "title": "Fundamentos de Growth Marketing", "subtitle": "Thiago Nigro • Módulo 3",
     "thumbnail": "https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=600&q=80",
     "duration": "45:30", "xp": 50, "progress": 65, "type": "course"},
    {"id": "2", "title": "Copywriting que Converte", "subtitle": "Ana Lima • Aula 7",
     "thumbnail": "https://images.unsplash.com/photo-1455390582262-044cdead277a?w=600&q=80",
     "duration": "32:15", "xp": 40, "progress": 30, "type": "course"},
    {"id": "3", "title": "Estratégias de Precificação", "subtitle": "Pedro Mendes • Aula 2",
     "thumbnail": "https://images.unsplash.com/photo-1554224155-8d04cb21cd6c?w=600&q=80",
     "duration": "28:00", "xp": 35, "progress": 80, "type": "masterclass"},
]

_recommended = [
    {"id": "4", "title": "Sales Machine: Vendas Previsíveis", "subtitle": "Masterclass com Aaron Ross",
     "thumbnail": "https://images.unsplash.com/photo-1552664730-d307ca884978?w=600&q=80",
     "duration": "2h 15min", "xp": 200, "type": "masterclass", "participants": 1240},
    {"id": "5", "title": "Liderança na Prática", "subtitle": "Curso completo • 8 módulos",
     "thumbnail": "https://images.unsplash.com/photo-1519389950473-47ba0277781c?w=600&q=80",
     "duration": "6h", "xp": 450, "type": "course", "participants": 890},
    {"id": "6", "title": "Branding Pessoal", "subtitle": "Construa sua marca",
     "thumbnail": "https://images.unsplash.com/photo-1493612276216-ee3925520721?w=600&q=80",
     "duration": "3h 30min", "xp": 280, "type": "course", "participants": 2100},
]

_collabs = [
    {"id": "8", "title": "G4 Educação x MUNDU", "subtitle": "Gestão de Alta Performance",
     "thumbnail": "https://images.unsplash.com/photo-1542744173-8e7e53415bb0?w=600&q=80",
     "duration": "4h", "xp": 600, "type": "collab", "badge": "Exclusivo", "participants": 3200},
    {"id": "9", "title": "StartSe Partnership", "subtitle": "Inovação e Tecnologia",
     "thumbnail": "https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=600&q=80",
     "duration": "3h 20min", "xp": 500, "type": "collab", "badge": "Novo", "participants": 1890},
]

_cases = [
    {"id": "11", "title": "Como cresci 300% em 6 meses", "subtitle": "por Lucas Ferreira • Case aprovado",
     "thumbnail": "https://images.unsplash.com/photo-1507679799987-c73779587ccf?w=600&q=80",
     "xp": 100, "type": "case", "badge": "Case Oficial", "participants": 456},
    {"id": "12", "title": "Estratégia de Comunidade", "subtitle": "por Marina Costa • Case aprovado",
     "thumbnail": "https://images.unsplash.com/photo-1522202176988-66273c2fd55f?w=600&q=80",
     "xp": 100, "type": "case", "badge": "Case Oficial", "participants": 312},
]

_challenges = [
    {"type": "weekly", "label": "Semanal", "title": "Maratona de Conteúdo",
     "description": "Assista 5 aulas completas esta semana e ganhe XP bônus.",
     "xp": 300, "progress": 60, "progress_text": "3 de 5 aulas concluídas"},
    {"type": "daily", "label": "Diário", "title": "Reflexão do Dia",
     "description": "Escreva uma reflexão sobre o último conteúdo assistido.",
     "xp": 50, "progress": 0, "progress_text": "Não iniciado"},
]


# ============================================
# VIEWS
# ============================================

@login_required(login_url='/login')
def index(request):
    return render(request, 'index.html', {
        'request': request,
        'continue_watching': _continue_watching,
        'recommended': _recommended,
        'collabs': _collabs,
        'cases': _cases,
        'challenges': _challenges,
    })


@login_required(login_url='/login')
def perfil(request):
    return render(request, 'perfil.html', {'request': request})


@login_required(login_url='/login')
def config(request):
    return render(request, 'config.html', {'request': request})


@login_required(login_url='/login')
def conteudos(request):
    modulos_db = Modulo.objects.all()
    progressos = {
        p.modulo_id: p.progresso
        for p in ProgressoModulo.objects.filter(usuario=request.user)
    }

    modules = []
    for mod in modulos_db:
        prog = progressos.get(mod.id, 0)
        concluidas = int(mod.total_aulas * prog / 100)
        modules.append({
            'id': str(mod.id),
            'title': mod.titulo,
            'description': mod.descricao,
            'thumbnail': mod.thumbnail,
            'totalLessons': mod.total_aulas,
            'completedLessons': concluidas,
            'progress': prog,
            'totalDuration': mod.duracao_total,
            'xpTotal': mod.xp_total,
            'level': mod.nivel,
            'certificate': mod.tem_certificado,
            'sections_count': mod.num_secoes,
        })

    return render(request, 'conteudos.html', {'request': request, 'modules': modules})


@login_required(login_url='/login')
def trilhas(request):
    progressos = {
        p.modulo_id: p.progresso
        for p in ProgressoModulo.objects.filter(usuario=request.user)
    }

    trilhas_list = []
    for trilha in Trilha.objects.prefetch_related('trilhamodulo_set__modulo').all():
        tms = TrilhaModulo.objects.filter(trilha=trilha).order_by('ordem').select_related('modulo')

        modulos_proc = []
        for tm in tms:
            prog = progressos.get(tm.modulo_id, 0)
            modulos_proc.append({
                'id': f'm{tm.modulo_id}',
                'title': tm.modulo.titulo,
                'duration': tm.modulo.duracao_total,
                'xp': tm.modulo.xp_total,
                'completed': prog == 100,
                'inProgress': 0 < prog < 100,
                'locked': tm.bloqueado,
                'prerequisite': tm.prerequisito,
            })

        total = len(modulos_proc)
        concluidos = sum(1 for m in modulos_proc if m['completed'])
        progresso_trilha = int(concluidos / total * 100) if total else 0

        trilhas_list.append({
            'id': str(trilha.id),
            'title': trilha.titulo,
            'description': trilha.descricao,
            'thumbnail': trilha.thumbnail,
            'area': trilha.area,
            'level': trilha.nivel,
            'objective': trilha.objetivo,
            'totalModules': total,
            'totalDuration': trilha.duracao_total,
            'xpTotal': trilha.xp_total,
            'progress': progresso_trilha,
            'hasCertificate': trilha.tem_certificado,
            'modules': modulos_proc,
        })

    return render(request, 'trilhas.html', {'request': request, 'trilhas': trilhas_list})


@login_required(login_url='/login')
def desafios(request):
    prog_map = {
        p.desafio_id: p.progresso
        for p in ProgressoDesafio.objects.filter(usuario=request.user)
    }

    def _build(tipo):
        result = []
        for d in Desafio.objects.filter(tipo=tipo, ativo=True):
            prog = prog_map.get(d.id, 0)
            result.append({
                'titulo': d.titulo,
                'desc': d.descricao,
                'xp': d.xp,
                'prog': prog,
                'meta': d.meta,
                'icon': d.icon,
                'comp': prog >= d.meta,
            })
        return result

    return render(request, 'desafios.html', {
        'request': request,
        'daily': _build('daily'),
        'weekly': _build('weekly'),
    })


@login_required(login_url='/login')
def ao_vivo(request):
    return render(request, 'ao_vivo.html', {'request': request})


@login_required(login_url='/login')
def insumos(request):
    return render(request, 'insumos.html', {'request': request})


@login_required(login_url='/login')
def networking(request):
    return render(request, 'networking.html', {'request': request})
