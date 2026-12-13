import { z } from 'zod'
import { RiskLevel, LiquidityNeed, InvestmentType } from '@/constants/enums'

const existingInvestmentOptionSchema = z.enum(['gold', 'equity', 'debt', 'crypto', 'none'])

export const portfolioFormSchema = z.object({
  age: z
    .number({ error: 'Age must be a number' })
    .int('Age must be a whole number')
    .min(18, 'You must be at least 18 years old')
    .max(100, 'Age must be at most 100'),
  amount: z
    .number({ error: 'Amount must be a number' })
    .positive('Amount must be greater than 0'),
  duration: z
    .number({ error: 'Duration must be a number' })
    .int('Duration must be a whole number')
    .min(1, 'Duration must be at least 1 year')
    .max(100, 'Duration must be at most 100 years'),
  risk_level: z.enum(RiskLevel, {
    error: 'Select a valid risk level',
  }),
  liquidity_need: z.enum(LiquidityNeed, {
    error: 'Select a valid liquidity need',
  }),
  investment_type: z.enum(InvestmentType, {
    error: 'Select a valid investment type',
  }),
  existing_investment: existingInvestmentOptionSchema,
}).superRefine((data, context) => {
  const minimum = data.investment_type === InvestmentType.MONTHLY ? 100 : 5000
  if (data.amount < minimum) {
    context.addIssue({
      code: z.ZodIssueCode.custom,
      path: ['amount'],
      message: `Minimum ${data.investment_type} investment is ₹${minimum}`,
    })
  }
})

export type PortfolioFormData = z.infer<typeof portfolioFormSchema>