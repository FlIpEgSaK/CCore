int	ft_toupper(int c)
{
	unsigned char	i;

	i = (unsigned char)c;
	if (i >= 'a' && i <= 'z')
		return (i -= 32);
	else
		return (c);
}
