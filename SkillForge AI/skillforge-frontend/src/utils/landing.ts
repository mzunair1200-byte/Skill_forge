/** Example job posts for the landing page's job board section (made-up companies, example pay). */
export interface ExampleJob {
  title: string;
  company: string;
  city: string;
  tags: string[];
  pay: string;
  have: string[];
  missing: string[];
  tone: string;
}

export const EXAMPLE_JOBS: ExampleJob[] = [
  {
    title: 'Junior Data Analyst', company: 'Nimbus Tech', city: 'Lahore', tags: ['On-site', 'Full time', 'Up to 1 year'],
    pay: 'PKR 70k to 100k a month', have: ['SQL', 'Python', 'Statistics', 'Excel', 'Data cleaning'], missing: ['Power BI', 'Tableau'],
    tone: 'bg-accent-soft text-accent-text',
  },
  {
    title: 'Frontend Developer Intern', company: 'Pixel Bay', city: 'Remote', tags: ['Remote', 'Internship', '3 to 6 months'],
    pay: 'Stipend PKR 30k a month', have: ['HTML', 'CSS', 'JavaScript', 'React'], missing: ['TypeScript', 'Testing'],
    tone: 'bg-success-soft text-success',
  },
  {
    title: 'Junior Cloud Engineer', company: 'Indus Systems', city: 'Islamabad', tags: ['Hybrid', 'Full time', '1 to 2 years'],
    pay: 'PKR 90k to 140k a month', have: ['Linux', 'Networking', 'Python'], missing: ['AWS', 'Docker', 'Terraform', 'Kubernetes', 'CI/CD'],
    tone: 'bg-warning-soft text-warning',
  },
];
