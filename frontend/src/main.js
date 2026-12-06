import { createApp, watch } from 'vue'
import App from './App.vue'
import router from './router'
import autoAnimate from '@formkit/auto-animate'
import { settings } from './settings'
import { restoreRememberedLogin } from './auth'

// CR27: "Zapamiętaj mnie" - przywracamy zapisane logowanie przed startem aplikacji
restoreRememberedLogin()

const app = createApp(App)
app.use(router)

// v-auto-animate, który da się wyłączyć w ustawieniach (CR20: wyłącz animacje)
const animated = new Set()
app.directive('auto-animate', {
  mounted(el, binding) {
    const controller = autoAnimate(el, binding.value || {})
    if (!settings.animationsOn) controller.disable()
    el.__autoAnimate = controller
    animated.add(controller)
  },
  unmounted(el) {
    animated.delete(el.__autoAnimate)
  },
})
watch(() => settings.animationsOn, on => {
  animated.forEach(c => (on ? c.enable() : c.disable()))
})

app.mount('#app')
