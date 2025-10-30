int	ft_tolower(int c)
{
	unsigned char	i;

	i = (unsigned char)c;
	if (i >= 'A' && i <= 'Z')
		return (i += 32);
        else
		return (c);
}
