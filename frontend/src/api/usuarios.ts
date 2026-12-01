import { apiFetch } from './client'
import type { Me } from './types'

export const getMe = () => apiFetch<Me>('/me')
