import { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { axiosInstance } from '@/api/axios'
import { portfolioResponseSchema } from '@/schemas/portfolio.schema'
import { normalizeError } from '@/utils/errorHandler'
import { useToast } from './useToast'
import type { PortfolioFormData } from '@/schemas/dashboard.schema'
import type { PortfolioResponse } from '@/types/portfolio.types'

export function usePortfolio() {
  const [data, setData]       = useState<PortfolioResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError]     = useState<string | null>(null)
  const navigate              = useNavigate()
  const toast                 = useToast()

  const generate = useCallback(
    async (payload: PortfolioFormData) => {
      setLoading(true)
      setError(null)

      try {
        const { data: raw } = await axiosInstance.post(
          '/api/generate-portfolio',
          {
            age: payload.age,
            risk_level: payload.risk_level,
            investment_amount: Number(payload.amount),
            investment_type: payload.investment_type,
            duration_years: Number(payload.duration),
            liquidity_need: payload.liquidity_need,
            existing_investment: payload.existing_investment,
          }
        )

        const parsed = portfolioResponseSchema.safeParse(raw)
        if (!parsed.success) {
          throw new Error('Invalid response from server. Please try again.')
        }

        const cleaned: PortfolioResponse = {
          ...parsed.data,
          portfolio: parsed.data.portfolio.filter(
            (item) => item.allocation_pct !== null
          ),
        }

        setData(cleaned)
        navigate('/portfolio', { state: { portfolio: cleaned } })
      } catch (err) {
        const normalized = normalizeError(err)
        setError(normalized.message)
        toast.error(normalized.message)
      } finally {
        setLoading(false)
      }
    },
    [navigate, toast]
  )

  return { generate, data, loading, error }
}