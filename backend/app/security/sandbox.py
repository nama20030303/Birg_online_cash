"""Deliberately isolated test environment; NEVER use real funds or real details."""
def sandbox_enabled(settings):
    return (settings.sbp_sandbox_enabled and settings.debug
            and settings.database_url == 'sqlite:////data/sbp-sandbox-v2.db')
