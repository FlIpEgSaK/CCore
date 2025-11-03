#include "libft.h"

char *ft_strrchr(const char *s, int c)
{
	const char	*p;
	unsigned char	uc;

	p = s + ft_strlen(s);
	uc = (unsigned char)c;
	while (p >= s)
	{

		if (*p == (unsigned char)uc)
			return ((char *)p);
		p--;
	}
	return (NULL);
}
