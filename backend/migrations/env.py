from alembic import context
from sqlalchemy import create_engine, pool

from codesentinel_api.config import Settings
from codesentinel_api.models import Base

config = context.config
target_metadata = Base.metadata


def migrate(connection):
    context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()


provided = config.attributes.get("connection")
if provided is not None:
    migrate(provided)
else:
    settings = Settings()
    if settings.database_url is None:
        raise RuntimeError("Set CODESENTINEL_DATABASE_URL before running migrations.")
    url = settings.database_url.get_secret_value()
    if context.is_offline_mode():
        context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
        with context.begin_transaction():
            context.run_migrations()
    else:
        engine = create_engine(url, poolclass=pool.NullPool, hide_parameters=True)
        with engine.connect() as connection:
            migrate(connection)
        engine.dispose()
