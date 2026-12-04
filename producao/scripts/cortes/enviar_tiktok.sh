#!/bin/bash
# Adiciona arquivos ao branch "tiktok" SEM apagar os que já estão lá. Não rode publicar_dia.py num contêiner novo:
# ele recria o branch só com o que existir em saida/, e saida/ não fica no git, então apagaria vídeos ainda agendados.
# uso: enviar_tiktok.sh <pasta_no_branch> arquivo1.mp4 [arquivo2.mp4 ...]
set -e
DIA=$1; shift
URL=$(git -C "$(dirname "$(readlink -f "$0")")" remote get-url origin)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
export GIT_DIR="$T/.git"; git init -q "$T"
git remote add origin "$URL"
git fetch -q --filter=blob:none --depth=1 origin tiktok
git read-tree FETCH_HEAD
for f in "$@"; do b=$(git hash-object -w "$f"); git update-index --add --cacheinfo 100644,"$b","$DIA/$(basename "$f")"; done
export GIT_AUTHOR_NAME=marcopmloa-commits GIT_AUTHOR_EMAIL=325399477+marcopmloa-commits@users.noreply.github.com
export GIT_COMMITTER_NAME=$GIT_AUTHOR_NAME GIT_COMMITTER_EMAIL=$GIT_AUTHOR_EMAIL
c=$(git commit-tree "$(git write-tree)" -p FETCH_HEAD -m "Vídeos novos em $DIA")
for t in 1 2 3 4; do git push -q origin "$c:refs/heads/tiktok" && break; sleep $((t*5)); done
for f in "$@"; do echo "$(basename "$f") $(curl -s -o /dev/null -w '%{http_code}' -r 0-100 "https://raw.githubusercontent.com/marcopmloa-commits/forjados-podcast/tiktok/$DIA/$(basename "$f")")"; done
