"""
Authentication utilities and providers
"""
from abc import ABC, abstractmethod
from flask import current_app, session, url_for, redirect
from flask_login import login_user, logout_user, current_user
from authlib.integrations.flask_client import OAuth
from app.auth.models import User
from app.extensions import db

class AuthProvider(ABC):
    """Abstract base class for authentication providers"""

    @abstractmethod
    def login(self, **kwargs):
        """Login user"""
        pass

    @abstractmethod
    def logout(self):
        """Logout user"""
        pass

    @abstractmethod
    def get_login_url(self):
        """Get login URL"""
        pass

class LocalAuthProvider(AuthProvider):
    """Local authentication provider using Flask-Login"""

    def login(self, username=None, password=None, remember_me=False):
        """Login user with username/password"""
        if not username or not password:
            return False, "Username and password are required"

        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user, remember=remember_me)
            return True, "Login successful"

        return False, "Invalid username or password"

    def logout(self):
        """Logout current user"""
        logout_user()
        return True, "Logout successful"

    def get_login_url(self):
        """Get login URL"""
        return url_for('auth.login')

class OpenIDAuthProvider(AuthProvider):
    """OpenID authentication provider"""

    def __init__(self):
        self.oauth = None
        self.client = None

    def _get_oauth_client(self):
        """Get or create OAuth client"""
        if self.client is not None:
            return self.client

        if not all([
            current_app.config.get('OPENID_CLIENT_ID'),
            current_app.config.get('OPENID_CLIENT_SECRET'),
            current_app.config.get('OPENID_DISCOVERY_URL')
        ]):
            return None

        # Initialize OAuth if not already done
        if self.oauth is None:
            from authlib.integrations.flask_client import OAuth
            self.oauth = OAuth(current_app)

        self.client = self.oauth.register(
            name='openid',
            client_id=current_app.config['OPENID_CLIENT_ID'],
            client_secret=current_app.config['OPENID_CLIENT_SECRET'],
            server_metadata_url=current_app.config['OPENID_DISCOVERY_URL'],
            client_kwargs={
                'scope': 'openid email profile'
            }
        )

        return self.client

    def login(self, **kwargs):
        """Initiate OpenID login - returns redirect response"""
        client = self._get_oauth_client()
        if not client:
            return False, "OpenID not configured properly"

        redirect_uri = url_for('auth.openid_callback', _external=True)
        return client.authorize_redirect(redirect_uri)

    def handle_callback(self, **kwargs):
        """Handle OpenID callback"""
        client = self._get_oauth_client()
        if not client:
            return False, "OpenID not configured properly"

        try:
            token = client.authorize_access_token()
            user_info = token.get('userinfo')

            if not user_info:
                return False, "Failed to get user info from provider"

            # Find or create user
            user = User.query.filter_by(openid_sub=user_info['sub']).first()
            if not user:
                # Check if user exists by email
                existing_user = User.query.filter_by(email=user_info['email']).first()
                if existing_user:
                    # Link existing account to OpenID
                    existing_user.openid_sub = user_info['sub']
                    db.session.commit()
                    user = existing_user
                else:
                    # Create new user
                    username = user_info.get('preferred_username') or user_info.get('name') or user_info['email'].split('@')[0]
                    user = User(
                        username=username,
                        email=user_info['email'],
                        openid_sub=user_info['sub']
                    )
                    db.session.add(user)
                    db.session.commit()

            login_user(user)
            return True, "Login successful"

        except Exception as e:
            current_app.logger.error(f"OpenID callback error: {str(e)}")
            return False, f"Login failed: {str(e)}"

    def logout(self):
        """Logout current user"""
        logout_user()
        return True, "Logout successful"

    def get_login_url(self):
        """Get OpenID login URL"""
        return url_for('auth.openid_login')

def get_auth_provider():
    """Get authentication provider based on configuration"""
    auth_type = current_app.config.get('AUTH_TYPE', 'local')

    if auth_type == 'openid':
        return OpenIDAuthProvider()
    else:
        return LocalAuthProvider()