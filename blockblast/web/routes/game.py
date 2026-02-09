"""Game page routes for Block Blast."""
from flask import Blueprint, render_template

bp = Blueprint('game', __name__)


@bp.route('/splash')
def splash():
    """Render animated splash screen."""
    return render_template('splash.html')


@bp.route('/home')
def home():
    """Render home/menu screen."""
    return render_template('home.html')


@bp.route('/play')
def play():
    """Render game board."""
    return render_template('game.html')


@bp.route('/stats')
def stats():
    """Render statistics screen."""
    return render_template('stats.html')


@bp.route('/settings')
def settings():
    """Render settings screen."""
    return render_template('settings.html')
