# hook2push notify action

Get a native push notification on your iPhone or Mac from a GitHub Actions workflow: when a build fails, a release
is published or a deploy finishes. Tapping the notification opens the workflow run.

It is a composite action with one `curl` call: no build step, no dependencies, no Docker image.
You need a [hook2push](https://hook2push.com) endpoint (create one in the
[app](https://apps.apple.com/app/id6839265008) or at [app.hook2push.com](https://app.hook2push.com)).

## Setup

1. Create an endpoint and copy its URL. If you switch it to **Secured**, copy its secret too.
2. In your repository, open **Settings → Secrets and variables → Actions** and add the secrets `HOOK2PUSH_URL` and,
   for a secured endpoint, `HOOK2PUSH_SECRET`.
3. Add a step:

```yaml
- uses: dtschannen/hook2push-action@v1
  with:
    url: ${{ secrets.HOOK2PUSH_URL }}
    secret: ${{ secrets.HOOK2PUSH_SECRET }}
```

With no other inputs the notification reads:

> **your-org/your-repo: success**
> CI on main · a155b5e Fix the login redirect

## Examples

### Notify when a job fails

```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npm ci && npm test

      - name: Push on failure
        if: failure()
        uses: dtschannen/hook2push-action@v1
        with:
          url: ${{ secrets.HOOK2PUSH_URL }}
          secret: ${{ secrets.HOOK2PUSH_SECRET }}
```

> **your-org/your-repo: failure**
> CI on main · a155b5e Fix the login redirect

### Notify on a release

```yaml
on:
  release:
    types: [published]

jobs:
  notify:
    runs-on: ubuntu-latest
    steps:
      - uses: dtschannen/hook2push-action@v1
        with:
          url: ${{ secrets.HOOK2PUSH_URL }}
          secret: ${{ secrets.HOOK2PUSH_SECRET }}
          title: "Released ${{ github.event.release.tag_name }}"
          message: ${{ github.event.release.name }}
          link: ${{ github.event.release.html_url }}
```

### Notify after a deploy, and urgently when it fails

```yaml
      - name: Deploy
        id: deploy
        run: ./deploy.sh production

      - name: Push the deploy
        if: success()
        uses: dtschannen/hook2push-action@v1
        with:
          url: ${{ secrets.HOOK2PUSH_URL }}
          title: "Deployed to production"
          link: https://yourapp.com

      - name: Push the failed deploy
        if: failure() && steps.deploy.outcome == 'failure'
        uses: dtschannen/hook2push-action@v1
        with:
          url: ${{ secrets.HOOK2PUSH_URL }}
          title: "Production deploy failed"
          time-sensitive: true
```

`time-sensitive: true` comes through even when a Focus (Do Not Disturb, Sleep) is on. Keep it for events that cannot wait.

## Inputs

| Input | Required | Default | Meaning |
| ----- | -------- | ------- | ------- |
| `url` | yes | | The endpoint URL. Pass it from a secret. |
| `secret` | no | | The endpoint secret (`whsec_...`), only for a secured endpoint. Pass it from a secret. |
| `title` | no | `<owner>/<repo>: <job status>` | First line, up to 120 characters. |
| `message` | no | `<workflow> on <branch> · <commit>` | The text, up to 1,000 characters. |
| `link` | no | The workflow run | An `https://` link opened on tap. Other schemes are ignored. |
| `time-sensitive` | no | `false` | `true` sends a time-sensitive notification. |
| `fail-on-error` | no | `false` | `true` fails the step when the push cannot be sent. |

By default a notification never breaks your workflow: when the endpoint refuses the request, cannot be reached or the
`url` is empty (secrets are not available to pull requests from forks), the step logs a warning and succeeds.
It retries twice on `429` and `503`.

The request is a form-encoded `POST` with `title`, `body`, `url` and, when set, `time_sensitive`, as described in the
[hook2push documentation](https://hook2push.com/docs). The step log shows the response, for example
`{"id": "...", "status": "accepted"}`. A `held` status means the monthly limit of your plan is used up; the
notification is stored in the app's inbox.

## License

[MIT](LICENSE) © Lemon Juice GmbH
