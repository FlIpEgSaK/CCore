#include "push_swap.h"

static size_t	ft_strlen(const char *s)
{
	size_t	i;

	i = 0;
	while (s[i])
		i++;
	return (i);
}

static char	*put_needle(const char *s, size_t start, size_t len)
{
	char	*p;
	size_t	i;

	p = malloc(len + 1);
	if (!p)
		return (NULL);
	i = 0;
	while (i < len)
	{
		p[i] = s[start + i];
		i++;
	}
	p[i] = '\0';
	return (p);
}

char	*ft_substr(const char *s, unsigned int start, size_t len)
{
	size_t	i;
	size_t	j;

	if (!s)
		return (NULL);
	i = ft_strlen(s);
	if ((size_t)start >= i)
		return (put_needle(s, 0, 0));
	if (len > i - (size_t)start)
		j = i - (size_t)start;
	else
		j = len;
	return (put_needle(s, (size_t)start, j));
}
