#!/bin/bash

# exit upon error
set -e

for D in */; do
  # skip dirs starting with zzz_ as well as hpmor-de/
  if [[ $D == zzz_*/ || $D == hpmor-de/ || $D == arduino-sensorics/ || $D == readout_MT681_electricity_meter/ ]]; then
    # || $D == korrekturleser/
    continue
  fi

  echo "==="
  echo "=== $D ===="
  echo "==="
  cd "$D"
  git pull || true
  # prek autoupdate --cooldown-days 7
  prek run --all-files --quiet || true

  if [[ $(git status --porcelain) ]]; then
    git add .github/workflows/check.yml || true
    git commit -m "check.yml: drop cspell" || true
    git push || true
  fi

  # Update pnpm to latest version
  # pnpm self-update
  #
  # prek run --all-files --quiet || true
  #
  # if [[ -f .github/dependabot.yml ]]; then
  #   cp ../dependabot.yml .github/
  #   git add .github/dependabot.yml || true
  #   git commit -m "Dependabot (GH actions only), quarterly" || true
  #   git push || true
  # fi

  # python ../git-hist-cleanup.py

  # prek run --all-files --quiet || true
  # prek run --all-files --quiet
  # if [[ $(git status --porcelain) ]]; then
  #   git add cspell.config.yaml || true
  #   git commit -m "cspell.config.yaml" || true
  #   git push || true
  # fi

  if [[ -f .pre-commit-config.yaml ]]; then
    git add .pre-commit-config.yaml || true
    git commit -m ".pre-commit-config.yaml" || true
    git push || true
  fi

  # prek run --all-files --quiet

  # if [ -f scripts/chk_js_package_audit.sh ]; then
  #   git pull || true
  #   sh scripts/chk_js_package_audit.sh
  #   git add package.json pnpm-lock.yaml pnpm-workspace.yaml || true
  #   git commit -m "Update packages" || true
  #   git push || true
  # fi

  # if [ -f renovate.json ]; then
  #   git pull || true
  #   cp ../renovate.json renovate.json
  #   git add renovate.json || true
  #   git commit -m "Update renovate.json" || true
  #   git push || true
  # fi

  # if [[ $(git status --porcelain) ]]; then
  #   if [ -f .github/workflows/check.yml ]; then
  #     git pull || true
  #     # prek run --all-files || true

  #     git add .github/workflows/check.yml || true
  #     git commit -m "Update check.yml" || true

  #     #   # git add .pre-commit-config.yaml || true
  #     #   # git commit -m ".pre-commit-config.yaml" || true

  #     #   # git add scripts/*.sh || true
  #     #   # git commit -m "Scripts" || true

  #     git push || true
  #   fi
  # fi
  # ../git-hist-cleanup.py

  # ../git-squash-same-message.sh
  # git checkout main
  # git pull

  # git checkout -- cspell-words.txt
  # echo shfmt >>cspell-words.txt
  # prek run --all-files

  # if [ -f cspell.config.yaml ]; then
  #   # prek run --all-files || true
  #   prek run --all-files
  #   # pnpm dlx cspell-cli@10.0.1 --unique --words-only .
  #   # git add cspell.config.yaml
  #   # git commit -m "chore: cspell.config.yaml"
  # fi

  # if [[ $(git status --porcelain) ]]; then
  #   FILE=.github/workflows/check.yml
  #   if [ -f $FILE ]; then
  #     git add $FILE
  #     git commit -m "chore: check.yml Gitleaks Cleanup"
  #   fi
  #   git push
  # fi

  # ../git-hist-cleanup.py
  # git add .pre-commit-config.yaml
  # git commit -m ".pre-commit-config.yaml"
  # git push

  # reset author
  # git rebase -r --root --exec 'git commit --amend --no-edit --author="Torben <59419684+entorb@users.noreply.github.com>"'
  # git push -f

  # revert changes to file
  # if [[ $(git status --porcelain) ]]; then
  #     git checkout -- pyproject.toml
  # fi

  # # update scripts from korrekturleser
  # if [[ $D == korrekturleser/ ]]; then
  #   cd ..
  # fi
  # rm -f scripts/chk_md_lint.sh
  # rm -f scripts/chk_ym_lint.sh
  # cp ../korrekturleser/scripts/chk_pre-commit.sh scripts/
  # cp ../korrekturleser/scripts/run_spelling.sh scripts/
  # cp ../korrekturleser/scripts/run_checks.sh scripts/
  # if [[ $(git status --porcelain) ]]; then
  #   git add scripts
  #   git commit -m "Update scripts from Korrekturleser"
  #   git push
  # fi
  # if [[ $(git status --porcelain) ]]; then
  # add only if exist
  # for f in scripts .pre-commit-config.yaml cspell-words.txt; do
  # 	[ -f "$f" ] && git add "$f"
  # done
  # for f in scripts .pre-commit-config.yaml cspell-words.txt; do
  #   [ -d "$f" ] && git add "$f"
  # done
  # git commit -m "prek: add shfmt"
  # git push
  # fi

  # if [[ $(git status --porcelain) ]]; then
  #     git add ruff.toml
  #     git commit -m "ruff.toml"
  #     git push
  # fi

  # ensure for all Python repos ruff is in check.yml
  # if [ -f pyproject.toml ]; then
  # if ! grep -q "ruff" .github/workflows/check.yml; then
  #     echo "Error: 'ruff' not found in check.yml" >&2
  # fi
  # fi

  # FILE="cspell.config.yaml"
  # if [ ! -f $FILE ]; then
  # echo "MISSING $FILE"
  # fi

  # yaml lint via ryl
  # uvx ryl@0.21.0 check -d '{extends: default, rules: {line-length: disable, truthy: disable}, ignore: [pnpm-lock.yaml]}' . --fix
  # git add cspell.config.yaml .github/workflows/*.yml
  # git commit -m "yaml lint"
  # git push

  cd ..
done

# spell:words prek rumdl hpmor korrekturleser cooldown pyproject
