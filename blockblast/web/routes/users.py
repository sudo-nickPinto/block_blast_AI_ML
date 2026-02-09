"""User page routes for Block Blast."""
from flask import Blueprint, render_template

bp = Blueprint('users', __name__, url_prefix='/users')


@bp.route('/')
def select():
    """Render user selection screen."""
    return render_template('users.html')


@bp.route('/profile')
def profile():
    """Render profile edit screen."""
    return render_template('profile.html')
