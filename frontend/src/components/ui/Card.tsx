import React from 'react';

interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  glow?: boolean;
  borderHover?: boolean;
  children: React.ReactNode;
}

export const Card: React.FC<CardProps> = ({
  glow = false,
  borderHover = true,
  children,
  className = '',
  ...props
}) => {
  return (
    <div
      className={`
        relative rounded-xl bg-slate-900/80 border border-slate-800/80 backdrop-blur-sm p-6
        ${borderHover ? 'hover:border-cyan-500/40 transition-colors duration-300' : ''}
        ${glow ? 'shadow-lg shadow-cyan-500/5' : ''}
        ${className}
      `}
      {...props}
    >
      {children}
    </div>
  );
};
