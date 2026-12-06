import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'
import ChallengeView from '@/views/ChallengeView.vue'

import ClobberGame from './components/ClobberGame.vue'
import ProfileView from './views/ProfileView.vue'
import FriendsView from './views/FriendsView.vue'
import HomeView from './views/HomeView.vue'
import RoomView from './views/RoomView.vue'
import AuthCallback from './views/AuthCallback.vue'
import TutorialView from './views/TutorialView.vue'
import SettingsView from './views/SettingsView.vue'
import ResetPasswordView from './views/ResetPasswordView.vue'
import ResetPasswordConfirmView from './views/ResetPasswordConfirmView.vue'

const routes = [
  { path: '/', name: 'LoginView', component: LoginView },
    { path: '/register', name: 'RegisterView', component: RegisterView },
    { path: '/challenge', name: 'ChallengeView', component: ChallengeView },
  { path: '/clob', name: 'ClobberTest', component: ClobberGame },
  { path: '/profile/:username', name: 'ProfileView', component: ProfileView },
  { path: '/friends', name: 'FriendsView', component: FriendsView },
  { path: '/home', name: 'HomeView', component: HomeView },
  { path: '/tutorial', name: 'TutorialView', component: TutorialView },
  { path: '/room/:code', name: 'RoomView', component: RoomView },
  { path: '/auth-callback', name: 'AuthCallback', component: AuthCallback },
  { path: '/settings', name: 'SettingsView', component: SettingsView },
  { path: '/reset-password', name: 'ResetPasswordView', component: ResetPasswordView },
  { path: '/reset-password/confirm', name: 'ResetPasswordConfirmView', component: ResetPasswordConfirmView },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Zalogowany (np. dzięki "Zapamiętaj mnie") nie musi drugi raz widzieć ekranu logowania
router.beforeEach(to => {
  if ((to.path === '/' || to.path === '/register') && sessionStorage.getItem('token')) {
    return '/home'
  }
})

export default router