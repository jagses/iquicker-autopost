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
2. **Create a Meta app.** Go to developers.facebook.com → My Apps → Create app. Pick the Instagram use case, then open **Instagram API setup with Instagram login**.
3. **Connect the account.** In that setup page, add @iquicker.app. If Meta asks, add it under App roles as an Instagram tester and accept the invite in Instagram (Settings → Apps and websites).
4. **Generate the token.** Click **Generate token** next to @iquicker.app. Make sure it has `instagram_business_basic`, `instagram_business_content_publish` and `instagram_business_manage_comments`. Copy the token.
5. **Give the token to GitHub.** In this repository: Settings → Secrets and variables → Actions → **New repository secret**. Name: `IG_TOKEN`. Paste the token. Never put the token in a file.
6. **Test safely first.** Settings → Secrets and variables → Actions → Variables → New variable `DRY_RUN` = `1`. Then Actions → IQuicker auto-post → **Run workflow**. The log shows what it *would* post. When it looks right, delete `DRY_RUN`.

That's it: from then on it posts on its own.

## Good to know

- **Token renewal:** the token lasts about 60 days. Generate a new one before it expires and replace the `IG_TOKEN` secret.
- **Stories:** the API can post the video as a Story, but it can't add link, poll or quiz stickers. Add those by hand if you want them. To turn Stories off, add the variable `STORIES` = `0`.
- **Missed posts:** if a post is more than 20 hours late (for example, before the token was added), it is skipped and marked `missed` in `posted.json`, so old Christmas posts never go out in January.
- **Changing the plan:** edit `schedule.json` on GitHub. Each entry has `publish_at` (with the `-04:00` Puerto Rico offset), `type` (`REELS` or `STORIES`), `video` and `caption`. To add a video, upload it to `videos/` first.
- **This repository must stay public**, because Instagram downloads each video from its public GitHub address. The videos are promo material anyway; the token stays private in Secrets.
