void	*ft_memcpy(void *dst, const void *src, size_t n)
{
	char	paste;
	const char	copy;
	size_t	i;

	if (dst == NULL && src == NULL)
		return (NULL);

	paste = (char *)dst;
	copy = (const char *)src;
	i = 0;
	while (i < n)
	{
		paste[i] = copy[i];
		i++;
	}
	return (dst);
}
