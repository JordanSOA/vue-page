import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import App from '@/App.vue'

const reply = (body, status = 200) => new Response(typeof body === 'string' ? body : JSON.stringify(body), { status })

describe('Chat-first portfolio', () => {
  let wrapper
  const type = async (text) => {
    await wrapper.find('input').setValue(text)
    await wrapper.find('form').trigger('submit')
  }
  const suggestion = (text) => wrapper.findAll('.suggestions button').find((b) => b.text() === text)

  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn())
    vi.spyOn(console, 'error').mockImplementation(() => {})
    wrapper = mount(App)
  })
  afterEach(() => {
    wrapper.unmount()
    vi.unstubAllGlobals()
    vi.restoreAllMocks()
  })

  it('always shows the profile and CV', () => {
    expect(wrapper.find('h1').text()).toBe('Jordan Soares')
    expect(wrapper.find('.cv').attributes('href')).toContain('23CVEN.pdf')
  })

  it.each([
    ['Show the experience', 'Capgemini for Engie'],
    ["What's the stack?", 'Unit testing'],
    ['Show me a project', 'GotHoops'],
    ['How do I reach Jordan?', 'LinkedIn']
  ])('answers "%s" without calling the AI', async (label, expected) => {
    await suggestion(label).trigger('click')
    expect(wrapper.find('.answer').text()).toContain(expected)
    expect(suggestion(label)).toBeUndefined()
    expect(fetch).not.toHaveBeenCalled()
  })

  it('sends a typed question and shows the formatted answer', async () => {
    fetch.mockResolvedValue(reply([{ output: 'Yes, **at Renault**.' }]))
    await type('Has Jordan led a product?')
    expect(wrapper.text()).toContain('Writing an answer')
    await flushPromises()
    const [, options] = fetch.mock.calls[0]
    expect(JSON.parse(options.body)).toEqual({ chatInput: 'Has Jordan led a product?' })
    expect(options.headers.SessionID).toBeTruthy()
    expect(wrapper.find('.markdown strong').text()).toBe('at Renault')
    expect(wrapper.find('input').element.value).toBe('')
  })

  it('keeps HTML, scripts and images from the AI out of the page', async () => {
    fetch.mockResolvedValue(reply({ output: '<img src=x onerror=alert(1)> [a](javascript:alert(1)) ![b](https://x.test/b.png)' }))
    await type('Hello')
    await flushPromises()
    expect(wrapper.find('.markdown').text()).toContain('<img')
    expect(wrapper.find('.markdown img').exists()).toBe(false)
    expect(wrapper.find('.markdown a[href^="javascript"]').exists()).toBe(false)
  })

  it.each([
    ['the network fails', () => Promise.reject(new TypeError('Failed to fetch'))],
    ['the webhook is not active', () => Promise.resolve(reply({ message: 'not registered' }, 404))],
    ['the answer is empty', () => Promise.resolve(reply([]))]
  ])('offers contact links and a retry when %s', async (_, failure) => {
    fetch.mockImplementationOnce(failure).mockResolvedValueOnce(reply([{ output: 'Back again' }]))
    await type('Hello')
    await flushPromises()
    const error = wrapper.find('[data-test="error"]')
    expect(error.text()).toContain('The AI is not responding')
    expect(error.find('a[href^="mailto:"]').exists()).toBe(true)
    await error.find('.retry').trigger('click')
    await flushPromises()
    expect(wrapper.find('[data-test="error"]').exists()).toBe(false)
    expect(wrapper.text()).toContain('Back again')
    expect(wrapper.findAll('[data-question]')).toHaveLength(1)
  })

  it('switches everything already on screen to French', async () => {
    await suggestion('Show the experience').trigger('click')
    await wrapper.find('[data-test="lang"]').trigger('click')
    expect(wrapper.find('.answer').text()).toContain('Capgemini pour Engie')
    expect(wrapper.find('.cv').attributes('href')).toContain('23CVFR.pdf')
    expect(document.documentElement.lang).toBe('fr')
  })

  it('switches the theme', async () => {
    const before = document.documentElement.dataset.theme
    await wrapper.find('[data-test="theme"]').trigger('click')
    expect(document.documentElement.dataset.theme).not.toBe(before)
  })
})
