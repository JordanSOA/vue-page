[![LinkedIn][linkedin-shield]][linkedin-url]

# About this project:

This personal project started after I graduated in web development, as a way to discover the VueJS framework, which I had not been able to practice during my training or my internship.

Since then, it has become my lab for AI: a chatbot that answers questions about my background, and [evals](https://github.com/JordanSOA/cv-chatbot-eval) that combine deterministic checks with an LLM as a judge.

Halfway between a portfolio and a CV, the prime purpose of this project is to expose information about my background, abilities, hobbies as well as achievements.

### Main challenges:

- **Chat-first experience**: a chat next to an always-visible profile, with suggested questions answered locally and free-form questions sent to an AI assistant through an n8n webhook
- **Reliable AI answers**: an evaluation set checking accuracy, missing information, personal data protection and prompt injection
- **Graceful failure**: retry and contact links when the assistant does not answer
- **Migration**: from Vue CLI, Vue 2 and Vuetify to Vite and Vue 3
- **Bilingual interface**: English and French with vue-i18n
- **Testing**: unit tests with Vitest and Vue Test Utils
- **Deployment**: static site on GitHub Pages


[linkedin-shield]: https://img.shields.io/badge/-LinkedIn-black.svg?style=for-the-badge&logo=linkedin&colorB=555
[linkedin-url]: https://www.linkedin.com/in/jordan-soares-dev-web/