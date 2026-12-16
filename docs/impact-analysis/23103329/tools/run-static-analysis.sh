#!/bin/sh
# AI-authored setup runner; emits syntax inventory, not resolved dependencies.
set -eu
repo_root=$(git rev-parse --show-toplevel)
common_git=$(git rev-parse --git-common-dir)
case "$common_git" in /*) ;; *) common_git="$repo_root/$common_git" ;; esac
image=${OSMAN_ANALYSIS_IMAGE:-python:2.7}
docker run --rm --network none \
  --mount "type=bind,source=$repo_root,target=/analysis,readonly" \
  --mount "type=bind,source=$common_git,target=/repo-git,readonly" \
  --workdir /analysis \
  --env GIT_DIR=/repo-git --env GIT_WORK_TREE=/analysis \
  --env PYTHONDONTWRITEBYTECODE=1 \
  "$image" python docs/impact-analysis/23103329/tools/static_analysis.py --json
