"""Busca os números no GitHub e redesenha o terminal. Roda na Action.

STATS_TOKEN (PAT somente leitura) inclui repositórios privados, sempre só em números:
nenhum nome de repositório é gravado. Sem ele, usa GITHUB_TOKEN e só dados públicos.
"""

import hashlib
import json
import os
import sys
import urllib.request

import build

LOGIN = "wagnerfgomes"
CACHE_FILE = build.STATS_FILE.with_name("loc_cache.json")
# commit maior que isso quase sempre é lockfile, build ou pasta vendorizada
MAX_LINES_PER_COMMIT = 5000


def graphql(token, query, **variables):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"Bearer {token}", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        payload = json.load(response)
    # a mensagem de erro pode citar repositório privado e o log da Action é público
    if "errors" in payload:
        kinds = {error.get("type", "UNKNOWN") for error in payload["errors"]}
        sys.exit(f"GraphQL request failed: {', '.join(sorted(kinds))}")
    return payload["data"]


USER_QUERY = """
query($login: String!) {
  user(login: $login) {
    id
    followers { totalCount }
    contributionsCollection { totalCommitContributions }
    publicRepos: repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
    privateRepos: repositories(ownerAffiliations: OWNER, privacy: PRIVATE) { totalCount }
  }
}
"""

REPOS_QUERY = """
query($login: String!, $cursor: String, $privacy: RepositoryPrivacy) {
  user(login: $login) {
    repositories(first: 50, after: $cursor, ownerAffiliations: OWNER, isFork: false, privacy: $privacy) {
      pageInfo { hasNextPage endCursor }
      nodes { id stargazerCount defaultBranchRef { target { oid } } }
    }
  }
}
"""

HISTORY_QUERY = """
query($id: ID!, $author: ID!, $cursor: String) {
  node(id: $id) {
    ... on Repository {
      defaultBranchRef { target { ... on Commit {
        history(first: 100, after: $cursor, author: {id: $author}) {
          pageInfo { hasNextPage endCursor }
          nodes { additions deletions }
        }
      } } }
    }
  }
}
"""


def list_repos(token, privacy):
    repos, cursor = [], None
    while True:
        page = graphql(token, REPOS_QUERY, login=LOGIN, cursor=cursor, privacy=privacy)["user"]["repositories"]
        repos += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            return repos
        cursor = page["pageInfo"]["endCursor"]


def lines_changed(token, repo_id, author_id):
    additions = deletions = 0
    cursor = None
    while True:
        node = graphql(token, HISTORY_QUERY, id=repo_id, author=author_id, cursor=cursor)["node"]
        history = node["defaultBranchRef"]["target"]["history"]
        for commit in history["nodes"]:
            if commit["additions"] + commit["deletions"] <= MAX_LINES_PER_COMMIT:
                additions += commit["additions"]
                deletions += commit["deletions"]
        if not history["pageInfo"]["hasNextPage"]:
            return additions, deletions
        cursor = history["pageInfo"]["endCursor"]


def collect(token, include_private):
    user = graphql(token, USER_QUERY, login=LOGIN)["user"]
    repos = list_repos(token, None if include_private else "PUBLIC")

    cache = json.loads(CACHE_FILE.read_text()) if CACHE_FILE.exists() else {}
    fresh = {}
    for repo in repos:
        if not repo["defaultBranchRef"]:
            continue
        key = hashlib.sha256(repo["id"].encode()).hexdigest()[:16]
        head = repo["defaultBranchRef"]["target"]["oid"]
        entry = cache.get(key)
        if not entry or entry[0] != head:
            entry = [head, *lines_changed(token, repo["id"], user["id"])]
        fresh[key] = entry
    CACHE_FILE.write_text(json.dumps(fresh, indent=0, sort_keys=True) + "\n")

    return {
        "public_repos": user["publicRepos"]["totalCount"],
        "private_repos": user["privateRepos"]["totalCount"] if include_private else None,
        "stars": sum(repo["stargazerCount"] for repo in repos),
        "followers": user["followers"]["totalCount"],
        "commits": user["contributionsCollection"]["totalCommitContributions"],
        "additions": sum(entry[1] for entry in fresh.values()),
        "deletions": sum(entry[2] for entry in fresh.values()),
    }


def main():
    private_token = os.environ.get("STATS_TOKEN")
    token = private_token or os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("set STATS_TOKEN or GITHUB_TOKEN")
    stats = collect(token, include_private=bool(private_token))
    build.STATS_FILE.write_text(json.dumps(stats, indent=2) + "\n")
    build.write("terminal.svg", build.terminal(stats))
    print(stats)


if __name__ == "__main__":
    main()
