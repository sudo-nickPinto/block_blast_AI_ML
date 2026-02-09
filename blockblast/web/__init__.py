"""Flask web application for Block Blast."""
from flask import Flask
from flask_cors import CORS

def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__,
                static_folder='static',
                template_folder='templates')
    
    # Enable CORS for development
    CORS(app)
    
    # Configuration
    app.config['SECRET_KEY'] = 'blockblast-secret-key'
    
    # Register blueprints
    from .routes import api, game, users
    app.register_blueprint(api.bp)
    app.register_blueprint(game.bp)
    app.register_blueprint(users.bp)
    
    # Register main route
    @app.route('/')
    def index():
        from flask import redirect, url_for
        return redirect(url_for('game.splash'))
    
    return app


def run_web_app(host='127.0.0.1', port=5000, debug=False):
    """Run the Flask web application."""
    app = create_app()
    app.run(host=host, port=port, debug=debug)


if __name__ == '__main__':
    run_web_app(debug=True)
