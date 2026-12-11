# IQuicker auto-poster

This repository posts the IQuicker Reels and Stories to **@iquicker.app** automatically, at the times in `schedule.json`, through the official Instagram API. It runs free on GitHub Actions: every 20 minutes it checks the queue and publishes anything that is due.

| File | What it is |
| --- | --- |
| `schedule.json` | The queue: 35 Reels (Dec 11 → Jan 9, Puerto Rico time) with their captions, each followed by a Story 2 hours later |
| `videos/` | The videos, converted to Instagram's upload format |
| `autopost/post.py` | Publishes what is due and writes `posted.json` (what was posted, with links) |
| `autopost/comments.py` | Writes `inbox.md`: unanswered comments with a friendly suggested reply. It never replies by itself |
| `.github/workflows/autopost.yml` | The timer that runs both scripts |

## One-time setup (about 15 minutes, all free)

Only you can do these steps, because they need your Instagram and Meta sign-ins.

1. **Make @iquicker.app a Business account.** In Instagram: Settings → Account type and tools → Switch to professional account → **Business**. (A Creator account can post Reels through the API, but not Stories.)
2. **Have a business portfolio.** Meta only shows the setup page to apps owned by a business portfolio. If you don't have one, create it free at business.facebook.com (it can be just "IQuicker").
3. **Create a Meta app.** At developers.facebook.com → My Apps → **Create app**. Pick the use case **Manage messaging & content on Instagram**, and connect the app to your business portfolio when asked.
4. **Generate the token.** In the app: **Use cases** → Manage messaging & content on Instagram → **Customize** → **API setup with Unified login**.
   - Click **Create new configuration**, then **Use this configuration**. Under **Edit permissions**, make sure `instagram_content_publish` and `instagram_manage_comments` are on. If it asks for a **Redirect URL**, use the web address of your IQuicker privacy policy page (any https page you own works) and click **Save**.
   - Click **Add account** and invite @iquicker.app as an **Instagram Tester**. Accept it in Instagram on the web: Settings → Website permissions → Apps and websites → **Tester Invites**.
   - Click **Generate token**, log in, and copy the token right away: Meta shows it only once.
   (Older apps that still show **API setup with Instagram login** also work: generate the token there instead.)
5. **Give the token to GitHub.** In this repository: Settings → Secrets and variables → Actions → **New repository secret**. Name: `IG_TOKEN`. Paste the token. Never put the token in a file.
6. **Test safely first.** Settings → Secrets and variables → Actions → Variables → New variable `DRY_RUN` = `1`. Then Actions → IQuicker auto-post → **Run workflow**. The log shows what it *would* post. When it looks right, delete `DRY_RUN`.

That's it: from then on it posts on its own.

## Good to know

- **Token renewal:** whether the token expires depends on the configuration (the dashboard shows it). If it expires, generate a new one and replace the `IG_TOKEN` secret.
- **Stories:** the API can post the video as a Story, but it can't add link, poll or quiz stickers. Add those by hand if you want them. To turn Stories off, add the variable `STORIES` = `0`.
- **Missed posts:** if a post is more than 20 hours late (for example, before the token was added), it is skipped and marked `missed` in `posted.json`, so old Christmas posts never go out in January.
- **Changing the plan:** edit `schedule.json` on GitHub. Each entry has `publish_at` (with the `-04:00` Puerto Rico offset), `type` (`REELS` or `STORIES`), `video` and `caption`. To add a video, upload it to `videos/` first.
- **This repository must stay public**, because Instagram downloads each video from its public GitHub address. The videos are promo material anyway; the token stays private in Secrets.
