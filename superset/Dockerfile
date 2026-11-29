FROM apache/superset:5.0.0
USER root
RUN pip install "snowflake-sqlalchemy<2" || uv pip install "snowflake-sqlalchemy<2"
USER superset