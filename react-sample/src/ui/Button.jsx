export default function Button({ variant = 'primary', size = 'lg', className = '', ...rest }) {
  return <button className={`btn btn-${variant} btn-${size} ${className}`} {...rest} />;
}
