FROM apache/superset:3.0.0

USER root

# Install postgres driver
RUN pip install --no-cache-dir psycopg2-binary==2.9.9

# Optional: copy a minimal superset_config.py for postgres connection via env
COPY docker/superset/superset_config.py /app/pythonpath/superset_config.py
COPY docker/superset/docker-init.sh /app/docker-init.sh
RUN chmod +x /app/docker-init.sh

USER superset

ENTRYPOINT ["/app/docker-init.sh"]
