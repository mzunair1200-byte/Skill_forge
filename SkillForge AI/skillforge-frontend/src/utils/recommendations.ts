import type { CareerRecommendation, RecommendationFactor } from '../API_Client/types';

/** The four career-fit factors (SRDS Algorithm 5.3), in plain words. */
export const FACTORS: Array<{ key: RecommendationFactor; label: string; help: string; notUsed: string }> = [
  { key: 'skill_match', label: 'Skills you have', help: 'share of the career’s skills you have', notUsed: 'Not used' },
  { key: 'semantic', label: 'Similar background', help: 'how close your profile is to the career', notUsed: 'Not used' },
  { key: 'market_demand', label: 'Job demand', help: 'job posts for this career', notUsed: 'There isn’t enough job post data yet' },
  { key: 'interest', label: 'Your interests', help: 'how well it fits your interests', notUsed: 'Add your interests on the Skills page' },
];

/**
 * The server's explanation without its closing "How the X% adds up: …" part and the left-out notes,
 * which the card already shows as factor rows.
 */
export function explanationText(explanation: string): string {
  return explanation.split(/ How the \d+% adds up/)[0];
}

export type FactorWeights = Record<RecommendationFactor, number>;

/** The server's default weights (config REC_WEIGHTS). */
export const DEFAULT_WEIGHTS: FactorWeights = { skill_match: 0.4, semantic: 0.3, market_demand: 0.2, interest: 0.1 };

const scoreOf = (r: CareerRecommendation, f: RecommendationFactor): number | null =>
  f === 'skill_match' ? r.skill_match_score : f === 'semantic' ? r.semantic_score : f === 'market_demand' ? r.demand_score : r.interest_score;

/**
 * Points each factor adds to the fit score with the given weights: factors without a score are left out
 * and the other weights are scaled up to add to 1 (as the server does, FR-39).
 */
export function pointsWith(r: CareerRecommendation, weights: FactorWeights): Record<RecommendationFactor, number | null> {
  const used = FACTORS.map((f) => f.key).filter((f) => scoreOf(r, f) !== null);
  const total = used.reduce((sum, f) => sum + weights[f], 0);
  const out = {} as Record<RecommendationFactor, number | null>;
  for (const f of FACTORS) {
    const s = scoreOf(r, f.key);
    out[f.key] = s === null ? null : total > 0 ? Math.round((weights[f.key] / total) * s * 10) / 10 : 0;
  }
  return out;
}

/** The server's points, or the same maths with the default weights for older responses. */
export function factorPoints(r: CareerRecommendation): Record<RecommendationFactor, number | null> {
  return r.contributions ?? pointsWith(r, DEFAULT_WEIGHTS);
}

/** Labels of the factors no recommendation could use. */
export function leftOutFactors(recs: CareerRecommendation[]): string[] {
  if (recs.length === 0) return [];
  return FACTORS.filter((f) => recs.every((r) => scoreOf(r, f.key) === null)).map((f) => f.label.toLowerCase());
}
