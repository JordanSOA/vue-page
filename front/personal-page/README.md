# Chat-first portfolio

Vue 3 and Vite, in English and French. Needs Node 22.22.2 or later.

```sh
npm install
npm run dev
npm run test:unit
npm run build     # writes dist/, for https://jordansoa.github.io/jordan-soares-app/
```

- Texts are in `src/locales`, links and skills in `src/data/profile.js`.
- Suggested questions are answered from those files. Typed questions go to the n8n webhook in `.env`.
- The webhook only answers while the n8n workflow is published, and it must allow the site's origin (`https://jordansoa.github.io`).
- Anyone can read the webhook address in the built site, so set rate and spending limits in the workflow.
