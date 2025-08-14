#!/usr/bin/env python
"""
Setup script for Flask Boilerplate
"""
import os
import sys
import subprocess
import secrets


def run_command(command, description):
    """Run a command and print status"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        if e.stdout:
            print(f"STDOUT: {e.stdout}")
        if e.stderr:
            print(f"STDERR: {e.stderr}")
        return False


def create_env_file():
    """Create .env file with secure defaults"""
    if os.path.exists('.env'):
        print("⚠️  .env file already exists, skipping creation")
        return True

    print("🔄 Creating .env file...")

    # Generate secure secret key
    secret_key = secrets.token_urlsafe(32)

    env_content = f"""# Flask Boilerplate Environment Configuration
# Generated on setup - modify as needed

# Authentication Configuration
AUTH_TYPE=local
SECRET_KEY={secret_key}

# Database Configuration
DATABASE_URL=sqlite:///app.db

# Internationalization
BABEL_DEFAULT_LOCALE=en
BABEL_DEFAULT_TIMEZONE=UTC

# OpenID Configuration (uncomment and configure if using AUTH_TYPE=openid)
# OPENID_CLIENT_ID=your-openid-client-id
# OPENID_CLIENT_SECRET=your-openid-client-secret
# OPENID_DISCOVERY_URL=https://accounts.google.com/.well-known/openid_configuration
"""

    with open('.env', 'w') as f:
        f.write(env_content)

    print("✅ .env file created successfully")
    return True


def setup_database():
    """Initialize and migrate database"""
    commands = [
        ("flask db init", "Initialize database migrations"),
        ("flask db migrate -m 'Initial migration'", "Create initial migration"),
        ("flask db upgrade", "Apply database migrations"),
        ("flask seed-db", "Seed database with sample data")
    ]

    for command, description in commands:
        if not run_command(command, description):
            return False

    return True


def install_dependencies():
    """Install Python dependencies"""
    return run_command("pip install -r requirements.txt", "Install Python dependencies")


def setup_translations():
    """Set up initial translations"""
    commands = [
        ("flask init-translations", "Initialize translations"),
        ("flask compile-translations", "Compile translations")
    ]

    for command, description in commands:
        if not run_command(command, description):
            # Translation setup is not critical, so we continue
            print(f"⚠️  {description} failed, but continuing...")

    return True


def main():
    """Main setup function"""
    print("🚀 Flask Boilerplate Setup")
    print("=" * 50)

    # Check if we're in a virtual environment
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("⚠️  Warning: You don't seem to be in a virtual environment")
        print("   It's recommended to run this in a virtual environment")
        response = input("   Continue anyway? (y/N): ")
        if response.lower() != 'y':
            print("❌ Setup cancelled")
            sys.exit(1)

    # Setup steps
    steps = [
        ("Create environment file", create_env_file),
        ("Install dependencies", install_dependencies),
        ("Setup database", setup_database),
        ("Setup translations", setup_translations)
    ]

    failed_steps = []

    for step_name, step_func in steps:
        print(f"\n📋 {step_name}")
        print("-" * 30)

        if not step_func():
            failed_steps.append(step_name)

    print("\n" + "=" * 50)

    if failed_steps:
        print("❌ Setup completed with errors:")
        for step in failed_steps:
            print(f"   - {step}")
        print("\nPlease check the errors above and fix them manually.")
    else:
        print("✅ Setup completed successfully!")
        print("\nNext steps:")
        print("1. Review and modify .env file if needed")
        print("2. Run 'flask run' to start the development server")
        print("3. Visit http://localhost:5000 in your browser")
        print("\nDefault users created:")
        print("- Admin: admin@example.com / password")
        print("- User: user@example.com / password")

    print("\n📖 For more information, see README.md")


if __name__ == "__main__":
    main()