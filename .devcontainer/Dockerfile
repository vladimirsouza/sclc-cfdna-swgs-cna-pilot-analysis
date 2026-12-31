FROM sclc-cna:test-1.0.0

# Create a non-root development user matching the Ubuntu user's UID and GID.
RUN groupadd --gid 1000 vscode \
    && useradd --uid 1000 --gid 1000 --create-home --shell /bin/bash vscode

USER vscode