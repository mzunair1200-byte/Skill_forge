import React from 'react';
import { ImageOff } from 'lucide-react';
import { PortfolioGuidance } from '../../API_Client/types';
import { Card, SectionTitle } from '../UI/primitives';

interface VisualMockupPreviewProps {
  guidance: PortfolioGuidance;
  className?: string;
}

/**
 * A simple sketch of the suggested portfolio, drawn with the suggested colours.
 * If no visual reference could be made, the written suggestions still apply.
 */
export const VisualMockupPreview: React.FC<VisualMockupPreviewProps> = ({ guidance, className = '' }) => {
  const visual = guidance.visual_reference;
  const palette = guidance.design_suggestions.color_palette;
  const available = visual && visual.generation_status !== 'unavailable';
  const layout = visual?.layout_type ?? 'grid';
  const projects = guidance.content_suggestions.projects.slice(0, layout === 'minimal' ? 2 : 3);

  return (
    <Card className={className}>
      <SectionTitle
        title="What it could look like"
        description="A rough sketch of the suggested layout and colours, to help you picture the result."
      />
      {!available ? (
        <div className="flex flex-col items-center gap-2 rounded-xl bg-soft px-6 py-10 text-center">
          <ImageOff size={22} className="text-fg-muted" aria-hidden="true" />
          <p className="text-sm font-medium">A preview isn’t available right now</p>
          <p className="max-w-sm text-[13px] text-fg-muted">All the suggestions on this page still apply.</p>
        </div>
      ) : (
        <div
          role="img"
          aria-label={`Sketch of a ${layout} portfolio layout using the suggested colours`}
          className="overflow-hidden rounded-xl border border-line"
          style={{ background: palette.background }}
        >
          <div className="flex items-center justify-between px-5 py-3" style={{ borderBottom: `1px solid ${palette.secondary}33` }}>
            <span className="h-2.5 w-20 rounded-full" style={{ background: palette.primary }} />
            <span className="flex gap-2">
              {[0, 1, 2].map((i) => (
                <span key={i} className="h-2 w-10 rounded-full" style={{ background: `${palette.secondary}66` }} />
              ))}
            </span>
          </div>
          <div className="px-5 py-7">
            <span className="block h-4 w-2/3 rounded" style={{ background: palette.primary }} />
            <span className="mt-2 block h-2.5 w-1/2 rounded" style={{ background: `${palette.secondary}88` }} />
            <span className="mt-4 inline-block h-7 w-24 rounded-md" style={{ background: palette.accent }} />
          </div>
          <div
            className={layout === 'timeline' ? 'flex flex-col gap-3 px-5 pb-6' : 'grid grid-cols-3 gap-3 px-5 pb-6'}
          >
            {projects.map((p, i) => (
              <div
                key={p.project_title}
                className={layout === 'bento' && i === 0 ? 'col-span-2 rounded-md p-3' : 'rounded-md p-3'}
                style={{ background: '#ffffff', border: `1px solid ${palette.secondary}33` }}
              >
                <span className="block h-12 rounded" style={{ background: `${palette.primary}22` }} />
                <span className="mt-2 block h-2 w-3/4 rounded-full" style={{ background: palette.primary }} />
                <span className="mt-1.5 block h-2 w-1/2 rounded-full" style={{ background: `${palette.secondary}66` }} />
              </div>
            ))}
          </div>
        </div>
      )}
    </Card>
  );
};

export default VisualMockupPreview;
