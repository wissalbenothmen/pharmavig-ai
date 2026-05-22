export interface User {
  id: string
  email: string
  full_name: string
  role: string
  organization: string | null
  account_status: string
  created_at: string
}

export interface Product {
  id: string
  name: string
  active_ingredient: string
  authorization_number: string | null
  sponsor_company: string | null
  smpc_events_json: string | null
  is_active: boolean
  created_at: string
}

export interface Case {
  id: string
  case_number: string
  product_id: string
  source_type: string
  received_date: string
  seriousness: string
  expectedness: string
  reporting_category: string
  submission_deadline: string | null
  narrative: string | null
  status: string
  created_by: string
  created_at: string
  updated_at: string | null
}

export interface CaseCoding {
  id: string
  case_id: string
  verbatim_term: string
  pt_code: string | null
  pt_text: string | null
  hlt_text: string | null
  soc_text: string | null
  confidence: number | null
  coder_type: string
  coded_at: string
}

export interface MedDRATerm {
  id: string
  pt_code: string
  pt_text: string
  hlt_code: string | null
  hlt_text: string | null
  soc_code: string | null
  soc_text: string | null
  status: string
  meddra_version: string
}

export interface SignalAlert {
  id: string
  product_id: string
  product_name?: string
  pt_code: string
  pt_text: string
  first_detected: string
  prr: number | null
  ror: number | null
  n: number
  status: string
  created_at: string
}

export interface SubmissionRecord {
  id: string
  case_id: string
  submission_type: string
  jurisdiction: string
  submitted_at: string | null
  status: string
  deadline: string | null
  created_at: string
}

export interface LiteratureArticle {
  id: string
  pmid: string
  title: string
  abstract: string | null
  journal: string | null
  publication_date: string | null
  relevance_score: number | null
  status: string
  created_at: string
}

export interface AnalyticsOverview {
  total_cases: number
  cases_by_status: Record<string, number>
  cases_by_source: Record<string, number>
  cases_by_seriousness: Record<string, number>
  pending_submissions: number
  open_signals: number
  signals_by_status: Record<string, number>
  literature_pending: number
  submission_compliance_rate: number
  ai_coverage_rate?: number
  ai_activity_30d?: {
    codings: number
    signals: number
    literature_screened: number
    voice_intakes: number
  }
}
