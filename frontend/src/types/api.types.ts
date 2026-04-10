export interface TokenResponse {
  access_token: string
  token_type: string
}

export interface UserResponse {
  id: string
  email: string
  username: string
}

export interface ApiError {
  detail: string
}
