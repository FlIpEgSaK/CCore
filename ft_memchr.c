#include "libft.h"

void *ft_memchr(const void *s, int c, size_t n)
{
	unsigned char	*p;
	unsigned char	uc;
	size_t	i;

	p = (unsigned char *)s;
	uc = (unsigned char)c;
	i = 0;

	while (i < n)
	{
		if (p[i] == uc)
			return ((void *) &p[i]);
		i++;
	}
	return (NULL);
}
