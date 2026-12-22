<script setup>
import { useI18n } from 'vue-i18n'
import portrait from '@/assets/img/persoPic.jpg'
import { CV, EMAIL, GITHUB, LINKEDIN } from '@/data/profile'

const { t, locale } = useI18n()
</script>

<template>
  <aside class="profile">
    <div class="court">
      <svg class="lines" aria-hidden="true" width="350" height="272" viewBox="0 0 350 272">
        <path d="M0 132H350" /><circle cx="175" cy="132" r="119" />
      </svg>
      <img :src="portrait" alt="Jordan Soares" width="212" height="212">
    </div>
    <div class="who">
      <div>
        <h1>Jordan Soares</h1>
        <p class="role">{{ t('profile.role') }}</p>
      </div>
      <p class="wide">{{ t('profile.blurb') }}</p>
      <p class="wide">{{ t('profile.now') }}</p>
      <a class="cv" :href="CV[locale]" target="_blank" rel="noopener">{{ t('profile.cv') }}</a>
      <nav class="wide links" :aria-label="t('profile.contact')">
        <a :href="LINKEDIN" target="_blank" rel="noopener">LinkedIn</a>
        <a :href="GITHUB" target="_blank" rel="noopener">GitHub</a>
        <a :href="`mailto:${EMAIL}`">{{ EMAIL }}</a>
      </nav>
    </div>
  </aside>
</template>

<style scoped>
.profile { flex: 0 0 350px; display: flex; flex-direction: column; overflow: hidden auto; background: var(--purple); color: #fff; }
.court { position: relative; height: 272px; flex: none; }
.lines { position: absolute; inset: 0; stroke: var(--gold); stroke-width: 5; fill: var(--purple); }
img { position: absolute; left: 69px; top: 26px; border-radius: 50%; object-fit: cover; object-position: 52% 30%; }
.who { flex: 1; display: flex; flex-direction: column; gap: 16px; padding: 0 32px 20px; }
h1 { font-size: 40px; line-height: 1.02; font-stretch: 118%; }
.role { margin-top: 6px; font-weight: 600; color: #fdcb5e; }
.cv { display: inline-flex; align-items: center; align-self: flex-start; min-height: 44px; padding: 0 20px; border-radius: 8px; background: var(--gold); color: #2a1145; font-weight: 700; text-decoration: none; }
.links { display: flex; flex-wrap: wrap; column-gap: 24px; margin-top: auto; }
.links a { display: flex; align-items: center; min-height: 44px; color: #fff; }

@media (max-width: 820px) {
  .profile { flex: none; flex-direction: row; align-items: center; overflow: hidden; }
  .court { width: 104px; height: 120px; }
  img { left: 16px; top: 22px; width: 76px; height: 76px; }
  .lines, .wide { display: none; }
  .who { gap: 8px; padding: 12px 16px 12px 0; }
  h1 { font-size: 23px; }
}
</style>
