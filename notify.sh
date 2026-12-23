#!/usr/bin/env bash
# Sends one push through hook2push. Called by action.yml; every input arrives as an H2P_* variable.

fail() {
  if [ "$H2P_FAIL_ON_ERROR" = "true" ]; then
    echo "::error::$1"
    exit 1
  fi
  echo "::warning::$1"
  exit 0
}

# Secrets are empty in pull requests from forks, so an empty URL only warns unless fail-on-error is set.
[ -n "${H2P_URL:-}" ] || fail "hook2push: the url input is empty, nothing was sent. Pass the endpoint URL, for example url: \${{ secrets.HOOK2PUSH_URL }}"

branch=${GITHUB_HEAD_REF:-$GITHUB_REF_NAME}
commit="${GITHUB_SHA:0:7}"
subject=${H2P_COMMIT_MESSAGE%%$'\n'*}
[ -n "$subject" ] && commit="$commit $subject"

title=${H2P_TITLE:-"$GITHUB_REPOSITORY: ${H2P_JOB_STATUS:-done}"}
message=${H2P_MESSAGE:-"$GITHUB_WORKFLOW on $branch · $commit"}
link=${H2P_LINK:-"$GITHUB_SERVER_URL/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID"}

# Form fields: no JSON encoder needed, and the API reads them the same way.
args=(--data-urlencode "title=$title" --data-urlencode "body=$message" --data-urlencode "url=$link")
[ "$H2P_TIME_SENSITIVE" = "true" ] && args+=(--data-urlencode "time_sensitive=true")
[ -n "${H2P_SECRET:-}" ] && args+=(-H "Authorization: Bearer $H2P_SECRET")

response=$(mktemp)
# --retry covers 429 and 503; --retry-max-time keeps a long Retry-After from holding the job.
status=$(curl -sS --max-time 10 --retry 2 --retry-max-time 15 -o "$response" -w '%{http_code}' "${args[@]}" "$H2P_URL")
curl_exit=$?
body=$(cat "$response")
rm -f "$response"

if [ "$curl_exit" -eq 0 ] && [ "$status" -ge 200 ] && [ "$status" -lt 300 ]; then
  echo "hook2push: $body"
  exit 0
fi

fail "hook2push: notification not sent (HTTP ${status:-000}) $body"
