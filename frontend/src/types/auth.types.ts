export interface LoginPayload {
  email:    string
  password: string
}

export interface AuthResponse {
  accessToken: string
  tokenType: 'bearer'
  expiresIn: number
}