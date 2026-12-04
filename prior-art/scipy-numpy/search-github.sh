#!/usr/bin/env bash
set -eu

search() {
    local repo=$1 query=$2 kind=${3:-issues}
    printf '\n%s / %s / %s\n' "$repo" "$kind" "$query"
    gh api -X GET "search/$kind" -f q="repo:$repo $query" -F per_page=50 \
        --jq '{
            total: .total_count,
            incomplete: .incomplete_results,
            results: [.items[] | {
                number, state, name: (.title // (.commit.message | split("\n")[0])),
                url: .html_url, sha
            } | with_entries(select(.value != null))]
        }'
}

case "$1" in
    scipy)
        repo=scipy/scipy
        for term in \
            'logrank in:title,body,comments' \
            '"log-rank" in:title,body,comments' \
            '"log rank" "overflow"' \
            '"logrank" integer' \
            '"at_risk_xy" OR "deaths_xy"' \
            '"survival" "variance" "overflow"' \
            '"logrank" "tied"' \
            '"logrank" "NaN"'; do
            search "$repo" "$term"
        done
        search "$repo" 'logrank' commits
        search "$repo" '"logrank" "overflow"' commits
        ;;
    numpy)
        repo=numpy/numpy
        for term in \
            '"MaskedArray.std" in:title,body,comments' \
            '"MaskedArray.std" "mean"' \
            '"masked" "precomputed mean"' \
            '"masked" "precalculated mean"' \
            '"ma.std" "mean" ignores' \
            '"MaskedArray" "silently ignore" "mean"' \
            '"masked array" "std" "mean" bug' \
            '"self.var" "mean" "std"' \
            '"mean keyword" "std"'; do
            search "$repo" "$term"
        done
        search "$repo" '"MaskedArray.std"' commits
        search "$repo" '"mean" "std" "masked"' commits
        ;;
    *) exit 2 ;;
esac
