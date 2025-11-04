#include "libft.h"

char *ft_substr(const char *s, unsigned int start, size_t len)
{
	char	*p;
	size_t	i;
	size_t	j;
	size_t	k;

	if (!s)
		return (NULL);
	i = ft_strlen(s);
	if ((size_t)start >= i)
	{
		p = malloc(1);
		if (!p)
			return (NULL);
		p[0] = '\0';
		return (p);
	}
	if (len > i - (size_t)start)
		j = i - (size_t)start;
	else
		j = len;
	p = malloc(j + 1);
	if (!p)
		return (NULL);
	k = 0;
	while (k < j)
	{
		p[k] = s[(size_t)start + k];
		k++;
	}
	p[k] = '\0';
	return (p);

}
