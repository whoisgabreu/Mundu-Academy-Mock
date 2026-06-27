from django.templatetags.static import static
from django.urls import reverse
from django.middleware.csrf import get_token
from markupsafe import Markup
from jinja2 import Environment


def url_for(endpoint, **kwargs):
    """Compatibilidade com sintaxe Flask: url_for('static', filename='...')"""
    if endpoint == 'static':
        return static(kwargs.get('filename', ''))
    return reverse(endpoint, kwargs=kwargs)


def csrf_input(request):
    """Gera o campo hidden com o token CSRF para usar em formulários Jinja2."""
    token = get_token(request)
    return Markup(f'<input type="hidden" name="csrfmiddlewaretoken" value="{token}">')


def environment(**options):
    env = Environment(**options)
    env.globals.update({
        'url_for': url_for,
        'csrf_input': csrf_input,
    })
    return env
